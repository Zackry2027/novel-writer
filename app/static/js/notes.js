// ─── Characters ────────────────────────────────────────────

window.renderCharactersTab = function(project) {
  const chars = State.characters || [];
  return `
    <div class="outline-section">
      <h2>角色 <button class="btn btn-sm btn-primary" onclick="showAddCharacterModal(${project.id})">+ 添加</button></h2>
      <div class="notes-grid" id="characters-grid">
        ${chars.length === 0 ? '<div class="empty-state"><p>还没有角色</p></div>' : chars.map(c => `
          <div class="note-card">
            <div class="note-card-actions">
              <button class="btn btn-ghost btn-sm" onclick="showEditCharacterModal(${project.id}, ${c.id})">✏️</button>
              <button class="btn btn-ghost btn-sm" onclick="deleteCharacter(${project.id}, ${c.id})">🗑️</button>
            </div>
            <div class="note-card-title">${htmlEscape(c.name)}</div>
            <div class="note-card-body">
              ${c.traits ? `<div><strong>性格：</strong>${htmlEscape(c.traits)}</div>` : ''}
              ${c.backstory ? `<div><strong>背景：</strong>${htmlEscape(c.backstory)}</div>` : ''}
              ${c.arc ? `<div><strong>成长弧：</strong>${htmlEscape(c.arc)}</div>` : ''}
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;
};

async function showAddCharacterModal(projectId) {
  const result = await showFormModal({
    title: '添加角色',
    fields: [
      { key: 'name', label: '姓名', value: '' },
      { key: 'traits', label: '性格特征', type: 'textarea', value: '' },
      { key: 'backstory', label: '背景故事', type: 'textarea', value: '' },
      { key: 'arc', label: '角色成长弧', type: 'textarea', value: '' },
    ],
    wide: true,
  });
  if (!result) return;
  try {
    await API.post(`/api/projects/${projectId}/notes/characters`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('添加失败: ' + err.message);
  }
}

async function showEditCharacterModal(projectId, charId) {
  const chars = State.characters;
  const c = chars.find(ch => ch.id === charId);
  if (!c) return;
  const result = await showFormModal({
    title: '编辑角色',
    fields: [
      { key: 'name', label: '姓名', value: c.name },
      { key: 'traits', label: '性格特征', type: 'textarea', value: c.traits },
      { key: 'backstory', label: '背景故事', type: 'textarea', value: c.backstory },
      { key: 'arc', label: '角色成长弧', type: 'textarea', value: c.arc },
    ],
    wide: true,
  });
  if (!result) return;
  try {
    await API.put(`/api/projects/${projectId}/notes/characters/${charId}`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('更新失败: ' + err.message);
  }
}

async function deleteCharacter(projectId, charId) {
  const ok = await showModal({ title: '确认删除', content: '<p>确定删除此角色吗？</p>', confirmText: '删除' });
  if (!ok) return;
  try {
    await API.del(`/api/projects/${projectId}/notes/characters/${charId}`);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('删除失败: ' + err.message);
  }
}

// ─── Locations ─────────────────────────────────────────────

window.renderLocationsTab = function(project) {
  const locs = State.locations || [];
  return `
    <div class="outline-section">
      <h2>地点 <button class="btn btn-sm btn-primary" onclick="showAddLocationModal(${project.id})">+ 添加</button></h2>
      <div class="notes-grid" id="locations-grid">
        ${locs.length === 0 ? '<div class="empty-state"><p>还没有地点</p></div>' : locs.map(l => `
          <div class="note-card">
            <div class="note-card-actions">
              <button class="btn btn-ghost btn-sm" onclick="showEditLocationModal(${project.id}, ${l.id})">✏️</button>
              <button class="btn btn-ghost btn-sm" onclick="deleteLocation(${project.id}, ${l.id})">🗑️</button>
            </div>
            <div class="note-card-title">${htmlEscape(l.name)}</div>
            <div class="note-card-body">
              ${l.description ? `<div>${htmlEscape(l.description)}</div>` : ''}
              ${l.significance ? `<div class="mt-8"><strong>意义：</strong>${htmlEscape(l.significance)}</div>` : ''}
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;
};

async function showAddLocationModal(projectId) {
  const result = await showFormModal({
    title: '添加地点',
    fields: [
      { key: 'name', label: '地点名称', value: '' },
      { key: 'description', label: '描述', type: 'textarea', value: '' },
      { key: 'significance', label: '在故事中的意义', type: 'textarea', value: '' },
    ],
    wide: true,
  });
  if (!result) return;
  try {
    await API.post(`/api/projects/${projectId}/notes/locations`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('添加失败: ' + err.message);
  }
}

async function showEditLocationModal(projectId, locId) {
  const locs = State.locations;
  const l = locs.find(loc => loc.id === locId);
  if (!l) return;
  const result = await showFormModal({
    title: '编辑地点',
    fields: [
      { key: 'name', label: '地点名称', value: l.name },
      { key: 'description', label: '描述', type: 'textarea', value: l.description },
      { key: 'significance', label: '在故事中的意义', type: 'textarea', value: l.significance },
    ],
    wide: true,
  });
  if (!result) return;
  try {
    await API.put(`/api/projects/${projectId}/notes/locations/${locId}`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('更新失败: ' + err.message);
  }
}

async function deleteLocation(projectId, locId) {
  const ok = await showModal({ title: '确认删除', content: '<p>确定删除此地点吗？</p>', confirmText: '删除' });
  if (!ok) return;
  try {
    await API.del(`/api/projects/${projectId}/notes/locations/${locId}`);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('删除失败: ' + err.message);
  }
}

// ─── Lore ──────────────────────────────────────────────────

window.renderLoreTab = function(project) {
  const lore = State.lore || [];
  const categories = [...new Set(lore.map(l => l.category))];
  return `
    <div class="outline-section">
      <h2>设定 <button class="btn btn-sm btn-primary" onclick="showAddLoreModal(${project.id})">+ 添加</button></h2>
      ${categories.length === 0 ? '<div class="empty-state"><p>还没有设定</p></div>' : categories.map(cat => `
        <h3 style="font-size:14px;margin-bottom:8px;margin-top:16px">${htmlEscape(cat)}</h3>
        <div class="notes-grid">
          ${lore.filter(l => l.category === cat).map(l => `
            <div class="note-card">
              <div class="note-card-actions">
                <button class="btn btn-ghost btn-sm" onclick="showEditLoreModal(${project.id}, ${l.id})">✏️</button>
                <button class="btn btn-ghost btn-sm" onclick="deleteLore(${project.id}, ${l.id})">🗑️</button>
              </div>
              <div class="note-card-title">${htmlEscape(l.title)}</div>
              <div class="note-card-body">${htmlEscape(l.content)}</div>
            </div>
          `).join('')}
        </div>
      `).join('')}
    </div>
  `;
};

async function showAddLoreModal(projectId) {
  const result = await showFormModal({
    title: '添加设定',
    fields: [
      { key: 'title', label: '条目名称', value: '' },
      { key: 'category', label: '分类', type: 'select', value: '设定', options: ['设定', '历史', '规则', '科技', '魔法', '文化', '其他'] },
      { key: 'content', label: '内容', type: 'textarea', value: '' },
    ],
    wide: true,
  });
  if (!result) return;
  try {
    await API.post(`/api/projects/${projectId}/notes/lore`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('添加失败: ' + err.message);
  }
}

async function showEditLoreModal(projectId, loreId) {
  const lore = State.lore;
  const l = lore.find(entry => entry.id === loreId);
  if (!l) return;
  const result = await showFormModal({
    title: '编辑设定',
    fields: [
      { key: 'title', label: '条目名称', value: l.title },
      { key: 'category', label: '分类', type: 'select', value: l.category, options: ['设定', '历史', '规则', '科技', '魔法', '文化', '其他'] },
      { key: 'content', label: '内容', type: 'textarea', value: l.content },
    ],
    wide: true,
  });
  if (!result) return;
  try {
    await API.put(`/api/projects/${projectId}/notes/lore/${loreId}`, result);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('更新失败: ' + err.message);
  }
}

async function deleteLore(projectId, loreId) {
  const ok = await showModal({ title: '确认删除', content: '<p>确定删除此设定吗？</p>', confirmText: '删除' });
  if (!ok) return;
  try {
    await API.del(`/api/projects/${projectId}/notes/lore/${loreId}`);
    navigate(`/project/${projectId}`);
  } catch (err) {
    alert('删除失败: ' + err.message);
  }
}
