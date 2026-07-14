const publishList = document.getElementById('publishList');

function getApprovedDrafts() {
  return JSON.parse(localStorage.getItem('approvedDrafts') || '[]');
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

function loadApprovedDrafts() {
  const drafts = getApprovedDrafts();

  if (drafts.length === 0) {
    publishList.innerHTML = '<div class="empty-state">No approved drafts yet.<br><a href="./approval.html">Go to approval queue →</a></div>';
    return;
  }

  publishList.innerHTML = drafts
    .map(
      (draft, index) => `
        <article class="draft-card">
          ${imageBlock(draft)}
          ${videoBlock(draft)}
          <div class="draft-card-top">
            <div class="badge-row">
              <span class="badge">${escapeHtml(draft.platform)}</span>
              <span class="badge type-badge">${escapeHtml(draft.contentTypeLabel || draft.contentType || '')}</span>
              <span class="badge success-badge">Approved</span>
            </div>
          </div>
          <h2>${escapeHtml(draft.scenario || draft.topic || '')}</h2>
          <div class="draft-content">
            <p><strong>Caption</strong><br />${escapeHtml(draft.caption)}</p>
            <p><strong>Script</strong><br />${escapeHtml(draft.videoScript)}</p>
          </div>
          <div class="schedule-row">
            <label for="publish-date-${index}">Publish date</label>
            <input id="publish-date-${index}" type="date" class="date-input" data-index="${index}" />
          </div>
          <button class="tiny-btn schedule-btn" data-index="${index}">Schedule post</button>
        </article>
      `,
    )
    .join('');

  document.querySelectorAll('.schedule-btn').forEach((button) => {
    button.addEventListener('click', () => {
      const index = Number(button.dataset.index);
      const draft = getApprovedDrafts()[index];
      const dateInput = document.querySelector(`.date-input[data-index="${index}"]`);
      const publishDate = dateInput.value;

      if (!publishDate) {
        alert('Pick a publish date first.');
        return;
      }

      const scheduledDrafts = JSON.parse(localStorage.getItem('scheduledDrafts') || '[]');
      scheduledDrafts.push({ ...draft, publishDate, scheduledAt: new Date().toISOString() });
      localStorage.setItem('scheduledDrafts', JSON.stringify(scheduledDrafts));

      const drafts = getApprovedDrafts();
      drafts.splice(index, 1);
      localStorage.setItem('approvedDrafts', JSON.stringify(drafts));

      loadApprovedDrafts();
    });
  });
}

loadApprovedDrafts();
