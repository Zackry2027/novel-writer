// ─── Project List Page ──────────────────────────────────────

async function renderProjectsList(app) {
  try {
    State.projects = await API.get('/api/projects');
  } catch { State.projects = []; }

  app.innerHTML = `
    <div class="header">
      <span class="header-title">小说写作助手</span>
      <span class="header-spacer"></span>
      <button class="btn btn-sm" onclick="showSettingsModal()">设置</button>
      <button class="btn btn-primary" onclick="showNewProjectModal()">+ 新建项目</button>
    </div>
    <div class="app-layout">
      <div class="main-content">
        <div class="project-grid" id="project-grid">
          ${State.projects.map(p => `
            <div class="project-card" onclick="navigate('/project/${p.id}')">
              <div class="project-card-title">${htmlEscape(p.title)}</div>
              <div class="project-card-meta">${htmlEscape(p.genre)} · ${htmlEscape(p.style)} · ${htmlEscape(p.author)}</div>
            </div>
          `).join('')}
          <div class="project-card project-card-new" onclick="showNewProjectModal()">
            + 新建项目
          </div>
        </div>
      </div>
    </div>
  `;
}

async function showNewProjectModal() {
  const result = await showFormModal({
    title: '新建项目',
    fields: [
      { key: 'title', label: '书名', value: '', placeholder: '输入书名' },
      { key: 'author', label: '作者', value: '', placeholder: '你的名字' },
      { key: 'genre', label: '体裁', type: 'select', value: '玄幻', options: ['玄幻', '科幻', '言情', '悬疑', '历史', '恐怖', '都市', '武侠', '奇幻', '其他'] },
      { key: 'style', label: '风格', type: 'select', value: '正剧', options: ['正剧', '轻松', '黑暗', '幽默', '严肃', '文艺'] },
    ],
  });
  if (!result) return;
  try {
    const project = await API.post('/api/projects', result);
    navigate(`/project/${project.id}`);
  } catch (err) {
    alert('创建失败: ' + err.message);
  }
}

// ─── Project Overview Page ─────────────────────────────────

async function renderOverviewPage(app, projectId) {
  let project, chapters, characters, locations, lore;
  try {
    [project, chapters, characters, locations, lore] = await Promise.all([
      API.get(`/api/projects/${projectId}`),
      API.get(`/api/projects/${projectId}/chapters`),
      API.get(`/api/projects/${projectId}/notes/characters`),
      API.get(`/api/projects/${projectId}/notes/locations`),
      API.get(`/api/projects/${projectId}/notes/lore`),
    ]);
  } catch (err) {
    app.innerHTML = `<div class="header"><span class="header-back" onclick="navigate('/')">← 返回</span></div><div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    return;
  }

  State.currentProject = project;
  State.chapters = chapters;
  State.characters = characters;
  State.locations = locations;
  State.lore = lore;

  app.innerHTML = `
    <div class="header">
      <span class="header-back" onclick="navigate('/')">← 返回</span>
      <span class="header-title">${htmlEscape(project.title)}</span>
      <span class="header-subtitle">${htmlEscape(project.genre)} · ${htmlEscape(project.style)}</span>
      <span class="header-spacer"></span>
      <button class="btn btn-sm" onclick="showSettingsModal()">设置</button>
      <button class="btn btn-sm" onclick="showEditProjectModal(${project.id})">编辑</button>
      <button class="btn btn-sm btn-danger" onclick="deleteProject(${project.id})">删除</button>
    </div>
    <div class="app-layout">
      ${renderOverviewSidebar(project, chapters)}
      <div class="main-content">
        <div class="page-content">
          <div id="overview-tab-content">${window.renderCharactersTab ? window.renderCharactersTab(project) : '<p>角色管理</p>'}</div>
        </div>
      </div>
    </div>
  `;

  // Attach note tab switching
  app.querySelectorAll('.note-tab').forEach(tab => {
    tab.onclick = () => switchOverviewTab(project, tab.dataset.tab);
  });
}

function renderOverviewSidebar(project, chapters) {
  const statusMap = { '大纲': 'draft', '写作中': 'writing', '已完成': 'done' };
  return `
    <div class="sidebar">
      <div class="sidebar-section">
        <div class="sidebar-section-title">章节</div>
        ${chapters.map(c => `
          <div class="sidebar-item" onclick="navigate('/project/${project.id}/write/${c.id}')">
            <span class="chapter-dot ${statusMap[c.status] || 'draft'}"></span>
            <span class="truncate">${c.chapter_number}. ${htmlEscape(c.title)}</span>
            <span class="sidebar-item-del" onclick="event.stopPropagation();deleteChapter(${c.id})" title="删除">×</span>
          </div>
        `).join('')}
        <div class="sidebar-item" style="color:#1a73e8;margin-top:4px" onclick="createChapter(${project.id})">
          + 新建章节
        </div>
      </div>
      <div class="sidebar-section">
        <div class="sidebar-section-title">导航</div>
        <div class="sidebar-item note-tab active" data-tab="characters" onclick="switchOverviewTab(${project.id},'characters')">角色</div>
        <div class="sidebar-item note-tab" data-tab="locations" onclick="switchOverviewTab(${project.id},'locations')">地点</div>
        <div class="sidebar-item note-tab" data-tab="lore" onclick="switchOverviewTab(${project.id},'lore')">设定</div>
      </div>
    </div>
  `;
}

async function switchOverviewTab(project, tab) {
  const tabs = document.querySelectorAll('.note-tab');
  tabs.forEach(t => t.classList.toggle('active', t.dataset.tab === tab));

  let html = '';
  if (tab === 'characters') {
    html = window.renderCharactersTab ? window.renderCharactersTab(project) : '<p>角色管理</p>';
  } else if (tab === 'locations') {
    html = window.renderLocationsTab ? window.renderLocationsTab(project) : '<p>地点管理</p>';
  } else if (tab === 'lore') {
    html = window.renderLoreTab ? window.renderLoreTab(project) : '<p>设定管理</p>';
  }
  const container = document.getElementById('overview-tab-content');
  if (container) container.innerHTML = html;
}

async function showEditProjectModal(projectId) {
  const project = State.currentProject;
  const result = await showFormModal({
    title: '编辑项目',
    fields: [
      { key: 'title', label: '书名', value: project.title },
      { key: 'author', label: '作者', value: project.author },
      { key: 'genre', label: '体裁', type: 'select', value: project.genre, options: ['玄幻', '科幻', '言情', '悬疑', '历史', '恐怖', '都市', '武侠', '奇幻', '其他'] },
      { key: 'style', label: '风格', type: 'select', value: project.style, options: ['正剧', '轻松', '黑暗', '幽默', '严肃', '文艺'] },
    ],
  });
  if (!result) return;
  try {
    await API.put(`/api/projects/${projectId}`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('更新失败: ' + err.message);
  }
}

async function deleteProject(projectId) {
  const ok = await showModal({
    title: '确认删除',
    content: '<p style="color:#6c757d">删除后所有章节和笔记将丢失，确定要删除吗？</p>',
    confirmText: '删除',
  });
  if (!ok) return;
  try {
    await API.del(`/api/projects/${projectId}`);
    navigate('/');
  } catch (err) {
    alert('删除失败: ' + err.message);
  }
}

async function deleteChapter(chapterId) {
  const ok = await showModal({
    title: '确认删除',
    content: '<p style="color:#6c757d">确定要删除该章节吗？内容将丢失。</p>',
    confirmText: '删除',
  });
  if (!ok) return;
  try {
    await API.del(`/api/chapters/${chapterId}`);
    location.reload();
  } catch (err) {
    alert('删除失败: ' + err.message);
  }
}

async function createChapter(projectId) {
  const result = await showFormModal({
    title: '新建章节',
    fields: [
      { key: 'title', label: '章节标题', value: `第${(State.chapters.length + 1)}章`, placeholder: '输入章节标题' },
    ],
  });
  if (!result) return;
  try {
    await API.post(`/api/projects/${projectId}/chapters`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('创建失败: ' + err.message);
  }
}
