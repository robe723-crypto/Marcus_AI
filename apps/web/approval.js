const queueList = document.getElementById('queueList');
const PENDING_KEY = 'pendingDrafts';

function getPendingDrafts() {
  return JSON.parse(localStorage.getItem(PENDING_KEY) || '[]');
}

function savePendingDrafts(drafts) {
  localStorage.setItem(PENDING_KEY, JSON.stringify(drafts));
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function imageBlock(draft) {
  if (!draft.imageUrl) return '';
  return `<img class="draft-image" src="${escapeHtml(draft.imageUrl)}" alt="Marcus post image" />`;
}

function videoBlock(draft) {
  if (!draft.videoUrl) return '';
  return `<video class="draft-video" src="${escapeHtml(draft.videoUrl)}" controls playsinline></video>`;
}

function loadDrafts() {
  const drafts = getPendingDrafts();

  if (drafts.length === 0) {
    queueList.innerHTML = '<div class="empty-state">No drafts in the approval queue yet.<br><a href="./index.html">Go create one →</a></div>';
    return;
  }

  queueList.innerHTML = drafts
    .map(
      (draft, index) => `
        <article class="draft-card" data-index="${index}">
          ${imageBlock(draft)}
          ${videoBlock(draft)}
          <div class="draft-card-top">
            <div class="badge-row">
              <span class="badge">${escapeHtml(draft.platform)}</span>
              <span class="badge type-badge">${escapeHtml(draft.contentTypeLabel || draft.contentType || '')}</span>
            </div>
            <div class="card-actions">
              <button class="tiny-btn reject-btn" data-index="${index}">Reject</button>
              <button class="tiny-btn approve-btn" data-index="${index}">Approve</button>
            </div>
          </div>
          <h2>${escapeHtml(draft.scenario || draft.topic || '')}</h2>
          <div class="review-controls">
            <label for="caption-${index}">Caption</label>
            <textarea id="caption-${index}" class="review-textarea caption-edit" data-index="${index}">${escapeHtml(draft.caption)}</textarea>

            <label for="script-${index}">Video Script</label>
            <textarea id="script-${index}" class="review-textarea script-edit" data-index="${index}">${escapeHtml(draft.videoScript)}</textarea>
          </div>
          <div class="draft-content">
            <p><strong>Hooks</strong><br />${draft.hooks.map((h) => `<span class="hook-pill">${escapeHtml(h)}</span>`).join(' ')}</p>
            <p><strong>Engagement prompts</strong><br />${draft.engagementPrompts.map((p) => `<span class="prompt-pill">${escapeHtml(p)}</span>`).join(' ')}</p>
          </div>
          <button class="tiny-btn save-btn" data-index="${index}">Save edits</button>
        </article>
      `,
    )
    .join('');

  document.querySelectorAll('.approve-btn').forEach((button) => {
    button.addEventListener('click', () => {
      const index = Number(button.dataset.index);
      const drafts = getPendingDrafts();
      const approved = drafts.splice(index, 1)[0];
      savePendingDrafts(drafts);

      const approvedDrafts = JSON.parse(localStorage.getItem('approvedDrafts') || '[]');
      approvedDrafts.push({ ...approved, status: 'approved', approvedAt: new Date().toISOString() });
      localStorage.setItem('approvedDrafts', JSON.stringify(approvedDrafts));

      loadDrafts();
    });
  });

  document.querySelectorAll('.reject-btn').forEach((button) => {
    button.addEventListener('click', () => {
      const index = Number(button.dataset.index);
      const drafts = getPendingDrafts();
      const rejected = drafts.splice(index, 1)[0];
      savePendingDrafts(drafts);

      const rejectedDrafts = JSON.parse(localStorage.getItem('rejectedDrafts') || '[]');
      rejectedDrafts.push({ ...rejected, status: 'rejected', rejectedAt: new Date().toISOString() });
      localStorage.setItem('rejectedDrafts', JSON.stringify(rejectedDrafts));

      loadDrafts();
    });
  });

  document.querySelectorAll('.save-btn').forEach((button) => {
    button.addEventListener('click', () => {
      const index = Number(button.dataset.index);
      const drafts = getPendingDrafts();
      const draft = drafts[index];
      if (!draft) return;

      draft.caption = queueList.querySelector(`.caption-edit[data-index="${index}"]`).value;
      draft.videoScript = queueList.querySelector(`.script-edit[data-index="${index}"]`).value;
      drafts[index] = draft;
      savePendingDrafts(drafts);
      loadDrafts();
    });
  });
}

loadDrafts();
