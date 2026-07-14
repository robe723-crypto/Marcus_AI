const calendarGrid = document.getElementById('calendarGrid');

function getCalendarItems() {
  return JSON.parse(localStorage.getItem('scheduledDrafts') || '[]');
}

function formatDateLabel(dateString) {
  const [year, month, day] = dateString.split('-').map(Number);
  const date = new Date(year, month - 1, day);
  return date.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' });
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function imageBlock(item) {
  if (!item.imageUrl) return '';
  return `<img class="draft-image calendar-image" src="${escapeHtml(item.imageUrl)}" alt="Marcus post image" />`;
}

function videoBlock(item) {
  if (!item.videoUrl) return '';
  return `<video class="draft-video calendar-video" src="${escapeHtml(item.videoUrl)}" controls playsinline></video>`;
}

function loadCalendar() {
  const items = getCalendarItems();

  if (items.length === 0) {
    calendarGrid.innerHTML = '<div class="empty-state">No scheduled posts yet.<br><a href="./publish.html">Go to publish dashboard →</a></div>';
    return;
  }

  calendarGrid.innerHTML = items
    .sort((a, b) => new Date(a.publishDate) - new Date(b.publishDate))
    .map(
      (item) => `
        <article class="calendar-card">
          ${imageBlock(item)}
          ${videoBlock(item)}
          <div class="draft-card-top">
            <span class="badge success-badge">${formatDateLabel(item.publishDate)}</span>
            <div class="badge-row">
              <span class="badge">${escapeHtml(item.platform)}</span>
              <span class="badge type-badge">${escapeHtml(item.contentTypeLabel || item.contentType || '')}</span>
            </div>
          </div>
          <h2>${escapeHtml(item.scenario || item.topic || '')}</h2>
          <p class="calendar-caption">${escapeHtml(item.caption)}</p>
        </article>
      `,
    )
    .join('');
}

loadCalendar();
