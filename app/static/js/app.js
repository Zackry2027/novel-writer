const State = {
  projects: [],
  currentProject: null,
  chapters: [],
  currentChapter: null,
  characters: [],
  locations: [],
  lore: [],
};

function navigate(path) {
  window.location.hash = path;
}

function getHash() {
  return window.location.hash.slice(1) || '/';
}

function render() {
  const hash = getHash();
  const app = document.getElementById('app');

  if (hash === '/' || hash === '') {
    renderProjectsList(app);
  } else if (hash.startsWith('/project/')) {
    const parts = hash.split('/');
    const projectId = parseInt(parts[2]);
    const sub = parts[3];
    if (sub === 'write' && parts[4]) {
      const chapterId = parseInt(parts[4]);
      renderWritingPage(app, projectId, chapterId);
    } else {
      renderOverviewPage(app, projectId);
    }
  } else {
    renderProjectsList(app);
  }
}

window.addEventListener('hashchange', render);
window.addEventListener('load', () => {
  render();
  checkModelStatus();
  injectSettingsButton();
});

function injectSettingsButton() {
  const btn = document.createElement('button');
  btn.className = 'btn btn-sm settings-btn';
  btn.textContent = '设置';
  btn.onclick = showSettingsModal;
  document.body.appendChild(btn);
}

async function checkModelStatus() {
  // No dedicated endpoint needed; AI features will show error if model not loaded
}

function showModal({ title, content, onConfirm, confirmText, cancelText, wide }) {
  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.innerHTML = `
    <div class="modal" style="${wide ? 'width:640px' : ''}">
      <div class="modal-title">${title}</div>
      <div class="modal-body">${content}</div>
      <div class="modal-actions">
        <button class="btn btn-cancel">${cancelText || '取消'}</button>
        <button class="btn btn-primary btn-confirm">${confirmText || '确认'}</button>
      </div>
    </div>
  `;
  document.body.appendChild(overlay);
  return new Promise((resolve) => {
    overlay.querySelector('.btn-cancel').onclick = () => {
      overlay.remove();
      resolve(null);
    };
    overlay.querySelector('.btn-confirm').onclick = () => {
      overlay.remove();
      resolve(true);
    };
    overlay.onclick = (e) => {
      if (e.target === overlay) { overlay.remove(); resolve(null); }
    };
  });
}

function showFormModal({ title, fields, onConfirm, wide }) {
  let html = '';
  for (const f of fields) {
    if (f.type === 'textarea') {
      html += `<div class="form-group"><label>${f.label}</label><textarea class="form-textarea" id="field-${f.key}" ${f.placeholder ? `placeholder="${f.placeholder}"` : ''}>${f.value || ''}</textarea></div>`;
    } else if (f.type === 'select') {
      html += `<div class="form-group"><label>${f.label}</label><select class="form-select" id="field-${f.key}">${f.options.map(o => `<option value="${o}" ${f.value === o ? 'selected' : ''}>${o}</option>`).join('')}</select></div>`;
    } else {
      html += `<div class="form-group"><label>${f.label}</label><input class="form-input" id="field-${f.key}" value="${f.value || ''}" ${f.placeholder ? `placeholder="${f.placeholder}"` : ''}></div>`;
    }
  }
  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.innerHTML = `
    <div class="modal" style="${wide ? 'width:640px' : ''}">
      <div class="modal-title">${title}</div>
      <div class="modal-body">${html}</div>
      <div class="modal-actions">
        <button class="btn btn-cancel">取消</button>
        <button class="btn btn-primary btn-confirm">${onConfirm ? '确认' : '创建'}</button>
      </div>
    </div>
  `;
  document.body.appendChild(overlay);
  return new Promise((resolve) => {
    overlay.querySelector('.btn-cancel').onclick = () => {
      overlay.remove();
      resolve(null);
    };
    overlay.querySelector('.btn-confirm').onclick = () => {
      const result = {};
      for (const f of fields) {
        const el = document.getElementById(`field-${f.key}`);
        result[f.key] = el ? el.value : '';
      }
      overlay.remove();
      if (onConfirm) onConfirm(result);
      resolve(result);
    };
    overlay.onclick = (e) => {
      if (e.target === overlay) { overlay.remove(); resolve(null); }
    };
  });
}

async function showSettingsModal() {
  let settings = { llm_mode: 'local', api_base_url: '', model_name: 'Qwen/Qwen2.5-7B-Instruct' };
  try {
    const res = await fetch('/api/settings');
    if (res.ok) settings = await res.json();
  } catch (e) {
    console.warn('Settings fetch failed:', e);
  }

  const modal = document.createElement('div');
  modal.className = 'modal-overlay';
  modal.innerHTML = `
    <div class="modal" style="width:600px">
      <div class="modal-title">设置</div>
      <div class="modal-body">
        <div class="form-group">
          <label>模型模式</label>
          <select class="form-select" id="set-llm-mode">
            <option value="local" ${settings.llm_mode === 'local' ? 'selected' : ''}>本地模型 (llama.cpp)</option>
            <option value="remote" ${settings.llm_mode === 'remote' ? 'selected' : ''}>远程 API (OpenAI 兼容)</option>
          </select>
        </div>
        <div id="remote-settings" style="${settings.llm_mode === 'remote' ? '' : 'display:none'}">
          <div class="form-group">
            <label>API 地址</label>
            <input class="form-input" id="set-api-url" value="${settings.api_base_url || 'https://api.siliconflow.cn/v1'}" placeholder="https://api.siliconflow.cn/v1">
          </div>
          <div class="form-group">
            <label>API Key</label>
            <input class="form-input" id="set-api-key" type="password" value="" placeholder="sk-...">
          </div>
          <div class="form-group">
            <label>模型名称</label>
            <input class="form-input" id="set-model" value="${settings.model_name || 'Qwen/Qwen2.5-7B-Instruct'}" placeholder="Qwen/Qwen2.5-7B-Instruct">
          </div>
        </div>
        <div class="form-group">
          <label>服务商预设</label>
          <select class="form-select" id="set-provider" onchange="fillProvider(this)">
            <option value="">手动输入</option>
            <option value="siliconflow">硅基流动 (免费额度~14M tokens)</option>
            <option value="minimax">MiniMax (注册送额度)</option>
            <option value="deepseek">DeepSeek (超低价 ~1元/M tokens)</option>
            <option value="dashscope">阿里云百炼 (通义千问，有免费额度)</option>
          </select>
        </div>
        <div style="font-size:12px;color:#6c757d;margin-top:-8px;margin-bottom:12px">
          选服务商后自动填入地址和模型，只需填 API Key
        </div>
      </div>
      <div class="modal-actions">
        <button class="btn btn-cancel" onclick="this.closest('.modal-overlay').remove()">取消</button>
        <button class="btn btn-primary" id="set-save-btn">保存并重启</button>
      </div>
    </div>
  `;
  document.body.appendChild(modal);

  document.getElementById('set-llm-mode').onchange = () => {
    const mode = document.getElementById('set-llm-mode').value;
    document.getElementById('remote-settings').style.display = mode === 'remote' ? '' : 'none';
  };

  window.fillProvider = (sel) => {
    const presets = {
      siliconflow: { url: 'https://api.siliconflow.cn/v1', model: 'Qwen/Qwen2.5-7B-Instruct' },
      minimax: { url: 'https://api.minimax.chat/v1', model: 'MiniMax-Text-01' },
      deepseek: { url: 'https://api.deepseek.com/v1', model: 'deepseek-chat' },
      dashscope: { url: 'https://dashscope.aliyuncs.com/compatible-mode/v1', model: 'qwen-plus' },
    };
    const p = presets[sel.value];
    if (!p) return;
    document.getElementById('set-api-url').value = p.url;
    document.getElementById('set-model').value = p.model;
  };

  document.getElementById('set-save-btn').onclick = async () => {
    const btn = document.getElementById('set-save-btn');
    btn.textContent = '保存中...';
    btn.disabled = true;
    try {
      await fetch('/api/settings', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          llm_mode: document.getElementById('set-llm-mode').value,
          api_base_url: document.getElementById('set-api-url')?.value || '',
          api_key: document.getElementById('set-api-key')?.value || '',
          model_name: document.getElementById('set-model')?.value || '',
        }),
      });
      modal.innerHTML = `
        <div class="modal" style="width:400px">
          <div class="modal-title">设置已保存</div>
          <div class="modal-body">
            <p>请重启服务器使设置生效：</p>
            <p style="color:#6c757d;font-size:13px">关掉当前窗口 → 双击 start.bat 重新启动</p>
          </div>
          <div class="modal-actions">
            <button class="btn btn-primary" onclick="this.closest('.modal-overlay').remove()">知道了</button>
          </div>
        </div>
      `;
    } catch (err) {
      alert('保存失败: ' + err.message);
      btn.textContent = '保存并重启';
      btn.disabled = false;
    }
  };
}

function htmlEscape(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr);
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
}
