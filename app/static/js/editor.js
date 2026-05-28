let _currentStreamActive = false;
let _currentStreamText = '';
let _currentAbort = null;

// ─── Writing Page ──────────────────────────────────────────

async function renderWritingPage(app, projectId, chapterId) {
  let project, chapter, chapters;
  try {
    [project, chapter, chapters] = await Promise.all([
      API.get(`/api/projects/${projectId}`),
      API.get(`/api/chapters/${chapterId}`),
      API.get(`/api/projects/${projectId}/chapters`),
    ]);
  } catch (err) {
    app.innerHTML = `<div class="header"><span class="header-back" onclick="navigate('/project/${projectId}')">← 返回</span></div><div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    return;
  }

  State.currentProject = project;
  State.currentChapter = chapter;
  State.chapters = chapters;

  const statusMap = { '大纲': 'draft', '写作中': 'writing', '已完成': 'done' };

  app.innerHTML = `
    <div class="header">
      <span class="header-back" onclick="navigate('/project/${projectId}')">← 项目概览</span>
      <span class="header-title">${htmlEscape(chapter.title)}</span>
      <span class="header-subtitle">
        ${chapters.filter(c => c.chapter_number <= chapter.chapter_number).reduce((s, c) => s + (c.content || '').length, 0)} 字
      </span>
      <span class="header-spacer"></span>
      <select class="form-select" style="width:auto" id="chapter-switcher" onchange="switchChapter(${projectId}, this.value)">
        ${chapters.map(c => `<option value="${c.id}" ${c.id === chapterId ? 'selected' : ''}>${c.chapter_number}. ${htmlEscape(c.title)}</option>`).join('')}
      </select>
      <button class="btn btn-sm btn-primary" onclick="saveChapter(${chapterId})">保存</button>
    </div>
    <div class="app-layout">
      ${renderWritingSidebar(projectId, chapter, chapters)}
      <div class="writing-main">
        <div class="writing-editor">
          <textarea id="editor-textarea" oninput="autoSaveChapter(${chapterId})">${htmlEscape(chapter.content || '')}</textarea>
        </div>
      </div>
      ${renderAIPanel(projectId, chapter)}
    </div>
  `;

  setupEditorAutoSave(chapterId);
}

function renderWritingSidebar(projectId, chapter, chapters) {
  const statusMap = { '大纲': 'draft', '写作中': 'writing', '已完成': 'done' };

  return `
    <div class="sidebar">
      <div class="sidebar-section">
        <div class="sidebar-section-title">章节列表</div>
        ${chapters.map(c => `
          <div class="sidebar-item ${c.id === chapter.id ? 'active' : ''}" onclick="navigate('/project/${projectId}/write/${c.id}')">
            <span class="chapter-dot ${statusMap[c.status] || 'draft'}"></span>
            <span class="truncate">${c.chapter_number}. ${htmlEscape(c.title)}</span>
            <span class="sidebar-item-del" onclick="event.stopPropagation();deleteChapter(${c.id})" title="删除">×</span>
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

function renderAIPanel(projectId, chapter) {
  return `
    <div class="right-panel" id="ai-panel">
      <div class="ai-section">
        <div class="ai-section-title">写作工具</div>
        <div class="ai-btn-group">
          <button class="btn btn-sm" onclick="aiContinue(${projectId}, ${chapter.id})">续写</button>
          <button class="btn btn-sm" onclick="aiPolish(${projectId}, ${chapter.id})">润色</button>
          <button class="btn btn-sm" onclick="aiSuggest(${projectId}, ${chapter.id})">剧情建议</button>
        </div>
      </div>
      <div class="ai-section">
        <div class="ai-section-title">参数</div>
        <div class="ai-params">
          <label>温度 <input type="range" min="0" max="2" step="0.1" value="0.7" id="ai-temp"><span class="value" id="ai-temp-val">0.7</span></label>
          <label>top_p <input type="range" min="0" max="1" step="0.05" value="0.9" id="ai-topp"><span class="value" id="ai-topp-val">0.90</span></label>
        </div>
      </div>
      <div class="ai-section">
        <div class="ai-section-title">生成结果</div>
        <div class="ai-output-area">
          <div class="ai-output" id="ai-output">
            <span class="placeholder">点击上方按钮开始生成</span>
          </div>
          <div class="ai-output-controls hidden" id="ai-controls">
            <button class="btn btn-sm btn-primary" onclick="acceptAIResult()">接受</button>
            <button class="btn btn-sm" onclick="rejectAIResult()">拒绝</button>
            <button class="btn btn-sm" onclick="regenerateAI(${projectId}, ${chapter.id})">重新生成</button>
          </div>
        </div>
      </div>
    </div>
  `;
}

// ─── AI Functions ──────────────────────────────────────────

function getAIParams() {
  const temp = parseFloat(document.getElementById('ai-temp')?.value || '0.7');
  const topp = parseFloat(document.getElementById('ai-topp')?.value || '0.9');
  return { temperature: temp, top_p: topp, max_tokens: 1024 };
}

async function aiContinue(projectId, chapterId) {
  const textarea = document.getElementById('editor-textarea');
  const text = textarea ? textarea.value : '';
  const output = document.getElementById('ai-output');
  const controls = document.getElementById('ai-controls');
  output.innerHTML = '<div class="spinner"></div> 生成中... <button class="btn btn-sm" onclick="stopAI()" style="margin-left:8px">暂停</button>';
  controls.classList.add('hidden');
  _currentStreamText = '';
  _currentStreamActive = true;
  _lastAIType = 'continue';
  _currentAbort = new AbortController();

  await API.streamPost(
    '/api/generate',
    { project_id: projectId, chapter_id: chapterId, prompt_type: 'continue', text, ...getAIParams() },
    (token) => {
      if (!_currentStreamActive) return;
      _currentStreamText += token;
      output.innerHTML = htmlEscape(_currentStreamText).replace(/\n/g, '<br>');
    },
    () => {
      _currentStreamActive = false;
      _currentAbort = null;
      if (_currentStreamText.trim()) {
        controls.classList.remove('hidden');
      } else {
        output.innerHTML = '<span class="placeholder">未生成内容</span>';
      }
    },
    (err) => {
      _currentStreamActive = false;
      _currentAbort = null;
      if (err === 'aborted') {
        controls.classList.remove('hidden');
      } else {
        output.innerHTML = `<span style="color:#dc3545">${htmlEscape(err)}</span>`;
      }
    },
    _currentAbort?.signal
  );
}

async function aiPolish(projectId, chapterId) {
  const textarea = document.getElementById('editor-textarea');
  const text = textarea ? textarea.value : '';
  // Use selection or last paragraph
  const selStart = textarea.selectionStart;
  const selEnd = textarea.selectionEnd;
  let selected = '';
  if (selStart !== selEnd) {
    selected = text.substring(selStart, selEnd);
  } else {
    // Use last paragraph
    const paragraphs = text.split('\n\n').filter(Boolean);
    selected = paragraphs[paragraphs.length - 1] || text.slice(-500);
  }

  const output = document.getElementById('ai-output');
  const controls = document.getElementById('ai-controls');
  output.innerHTML = '<div class="spinner"></div> 润色中... <button class="btn btn-sm" onclick="stopAI()" style="margin-left:8px">暂停</button>';
  controls.classList.add('hidden');
  _currentStreamText = '';
  _currentStreamActive = true;
  _lastAIType = 'polish';
  _currentAbort = new AbortController();

  await API.streamPost(
    '/api/generate',
    { project_id: projectId, chapter_id: chapterId, prompt_type: 'polish', text: selected, ...getAIParams() },
    (token) => {
      if (!_currentStreamActive) return;
      _currentStreamText += token;
      output.innerHTML = htmlEscape(_currentStreamText).replace(/\n/g, '<br>');
    },
    () => {
      _currentStreamActive = false;
      _currentAbort = null;
      if (_currentStreamText.trim()) controls.classList.remove('hidden');
      else output.innerHTML = '<span class="placeholder">未生成内容</span>';
    },
    (err) => {
      _currentStreamActive = false;
      _currentAbort = null;
      if (err === 'aborted') { controls.classList.remove('hidden'); return; }
      output.innerHTML = `<span style="color:#dc3545">${htmlEscape(err)}</span>`;
    },
    _currentAbort?.signal
  );
}

async function aiSuggest(projectId, chapterId) {
  const textarea = document.getElementById('editor-textarea');
  const text = textarea ? textarea.value : '';
  const output = document.getElementById('ai-output');
  const controls = document.getElementById('ai-controls');
  output.innerHTML = '<div class="spinner"></div> 生成中... <button class="btn btn-sm" onclick="stopAI()" style="margin-left:8px">暂停</button>';
  controls.classList.add('hidden');
  _currentStreamText = '';
  _currentStreamActive = true;
  _lastAIType = 'suggest';
  _currentAbort = new AbortController();

  await API.streamPost(
    '/api/generate',
    { project_id: projectId, chapter_id: chapterId, prompt_type: 'suggest', text, ...getAIParams() },
    (token) => {
      if (!_currentStreamActive) return;
      _currentStreamText += token;
      output.innerHTML = htmlEscape(_currentStreamText).replace(/\n/g, '<br>');
    },
    () => {
      _currentStreamActive = false;
      _currentAbort = null;
      if (_currentStreamText.trim()) controls.classList.remove('hidden');
      else output.innerHTML = '<span class="placeholder">未生成内容</span>';
    },
    (err) => {
      _currentStreamActive = false;
      _currentAbort = null;
      if (err === 'aborted') { controls.classList.remove('hidden'); return; }
      output.innerHTML = `<span style="color:#dc3545">${htmlEscape(err)}</span>`;
    },
    _currentAbort?.signal
  );
}

function stopAI() {
  if (_currentAbort) {
    _currentAbort.abort();
    _currentAbort = null;
    _currentStreamActive = false;
  }
}

let _lastAIType = '';
let _lastAIParams = {};

async function regenerateAI(projectId, chapterId) {
  // Re-call the last AI function
  if (_lastAIType === 'continue') await aiContinue(projectId, chapterId);
  else if (_lastAIType === 'polish') await aiPolish(projectId, chapterId);
  else if (_lastAIType === 'suggest') await aiSuggest(projectId, chapterId);
}

function acceptAIResult() {
  const textarea = document.getElementById('editor-textarea');
  if (!textarea) return;
  const text = _currentStreamText;
  if (!text.trim()) return;

  const cursorPos = textarea.selectionStart;
  const before = textarea.value.substring(0, cursorPos);
  const after = textarea.value.substring(cursorPos);
  textarea.value = before + text + after;
  textarea.selectionStart = textarea.selectionEnd = cursorPos + text.length;
  textarea.dispatchEvent(new Event('input'));

  document.getElementById('ai-controls').classList.add('hidden');
  document.getElementById('ai-output').innerHTML = '<span class="placeholder">已接受 ✓</span>';
  _currentStreamText = '';
}

function rejectAIResult() {
  document.getElementById('ai-controls').classList.add('hidden');
  document.getElementById('ai-output').innerHTML = '<span class="placeholder">已拒绝</span>';
  _currentStreamText = '';
  _currentStreamActive = false;
}

// ─── Save & Auto-save ─────────────────────────────────────

let _saveTimer = null;

function setupEditorAutoSave(chapterId) {
  const textarea = document.getElementById('editor-textarea');
  if (!textarea) return;
  textarea.addEventListener('input', () => {
    clearTimeout(_saveTimer);
    _saveTimer = setTimeout(() => autoSaveChapter(chapterId), 2000);
  });
}

async function autoSaveChapter(chapterId) {
  const textarea = document.getElementById('editor-textarea');
  if (!textarea) return;
  const content = textarea.value;
  const wordCount = content.length;
  try {
    await API.put(`/api/chapters/${chapterId}`, { content, word_count: wordCount, status: '写作中' });
  } catch {}
}

async function saveChapter(chapterId) {
  const textarea = document.getElementById('editor-textarea');
  if (!textarea) return;
  const content = textarea.value;
  const wordCount = content.length;
  try {
    await API.put(`/api/chapters/${chapterId}`, { content, word_count: wordCount, status: '写作中' });
    // Flash feedback
    const btn = document.querySelector('.header .btn-primary');
    if (btn) { btn.textContent = '已保存 ✓'; setTimeout(() => { btn.textContent = '保存'; }, 2000); }
  } catch (err) {
    alert('保存失败: ' + err.message);
  }
}

function switchChapter(projectId, chapterId) {
  navigate(`/project/${projectId}/write/${chapterId}`);
}

// ─── Chapter management ───────────────────────────────────

let _lastDeleteId = null;

async function deleteChapter(chapterId) {
  const ok = await showModal({ title: '确认删除', content: '<p>确定要删除此章节吗？</p>', confirmText: '删除' });
  if (!ok) return;
  try {
    await API.del(`/api/chapters/${chapterId}`);
    // Remove from DOM instantly
    document.querySelectorAll('.sidebar-item').forEach(el => {
      const onclick = el.getAttribute('onclick') || '';
      if (onclick.includes(`write/${chapterId}`) || onclick.includes(`deleteChapter(${chapterId})`)) {
        el.remove();
      }
    });
    // Remove from state
    State.chapters = (State.chapters || []).filter(c => c.id !== chapterId);
    // If current chapter was deleted, go back
    if (State.currentChapter?.id === chapterId) {
      navigate(`/project/${State.currentProject?.id || ''}`);
    }
  } catch (err) {
    alert('删除失败: ' + err.message);
  }
}
