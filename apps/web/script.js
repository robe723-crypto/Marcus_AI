const API_URL = 'http://127.0.0.1:8000';

const form = document.getElementById('generateForm');
const contentTypeInput = document.getElementById('contentType');
const scenarioInput = document.getElementById('scenario');
const platformInput = document.getElementById('platform');
const statusBox = document.getElementById('statusBox');
const results = document.getElementById('results');
const hooksList = document.getElementById('hooksList');
const captionText = document.getElementById('captionText');
const scriptText = document.getElementById('scriptText');
const engagementList = document.getElementById('engagementList');
const healthBtn = document.getElementById('healthBtn');
const queueDraftBtn = document.getElementById('queueDraftBtn');
const generateImageBtn = document.getElementById('generateImageBtn');
const generatedImage = document.getElementById('generatedImage');
const imagePlaceholder = document.getElementById('imagePlaceholder');
const imageStatus = document.getElementById('imageStatus');
const aiBadge = document.getElementById('aiBadge');
const generateVideoBtn = document.getElementById('generateVideoBtn');
const generatedVideo = document.getElementById('generatedVideo');
const videoZone = document.getElementById('videoZone');
const videoStatus = document.getElementById('videoStatus');

let currentDraft = null;

function showStatus(message, isError = false) {
  statusBox.classList.remove('hidden');
  statusBox.textContent = message;
  statusBox.style.background = isError ? '#fff1f0' : '#f8f4ec';
}

async function checkHealth() {
  try {
    const response = await fetch(`${API_URL}/health`);
    const data = await response.json();
    const claude = data.claude_enabled ? '✓ Claude' : '○ Claude (no key)';
    const leo = data.leonardo_enabled ? '✓ Leonardo' : '○ Leonardo (no key)';
    showStatus(`API online — ${claude} · ${leo}`);
  } catch {
    showStatus('API offline. Run: uvicorn app.main:app --reload', true);
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const contentType = contentTypeInput.value;
  const scenario = scenarioInput.value.trim();
  const platform = platformInput.value;

  if (!scenario) {
    showStatus('Describe the scenario first.', true);
    return;
  }

  showStatus('Generating Marcus content...');
  results.classList.add('hidden');

  try {
    const response = await fetch(`${API_URL}/content/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ contentType, scenario, platform }),
    });

    if (!response.ok) throw new Error('Request failed');

    const data = await response.json();

    currentDraft = {
      contentType,
      contentTypeLabel: contentTypeInput.options[contentTypeInput.selectedIndex].text,
      scenario,
      platform,
      caption: data.caption,
      videoScript: data.videoScript,
      hooks: data.hooks,
      engagementPrompts: data.engagementPrompts,
      imagePrompt: data.imagePrompt,
      imageUrl: null,
      videoUrl: null,
      generatedByAI: data.generatedByAI,
    };

    hooksList.innerHTML = data.hooks.map((h) => `<li>${h}</li>`).join('');
    captionText.textContent = data.caption;
    scriptText.textContent = data.videoScript;
    engagementList.innerHTML = data.engagementPrompts.map((p) => `<li>${p}</li>`).join('');

    aiBadge.classList.toggle('hidden', !data.generatedByAI);

    generatedImage.classList.add('hidden');
    imagePlaceholder.classList.remove('hidden');
    imageStatus.textContent = '';
    videoZone.classList.add('hidden');
    videoStatus.textContent = '';

    results.classList.remove('hidden');
    showStatus('Draft ready. Generate an image or queue it for approval.');
  } catch {
    showStatus('Could not generate content. Is the API running?', true);
  }
});

generateImageBtn.addEventListener('click', async () => {
  if (!currentDraft) {
    showStatus('Generate a draft first.', true);
    return;
  }

  imageStatus.textContent = 'Generating image...';
  generateImageBtn.disabled = true;

  try {
    const response = await fetch(`${API_URL}/image/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        scenario: currentDraft.scenario,
        contentType: currentDraft.contentType,
      }),
    });

    const data = await response.json();

    if (data.imageUrl) {
      currentDraft.imageUrl = data.imageUrl;
      generatedImage.src = data.imageUrl;
      generatedImage.classList.remove('hidden');
      imagePlaceholder.classList.add('hidden');
      imageStatus.textContent = 'Image ready. Now click "Animate image → video" to bring it to life.';
      updateVideoBtn();
    } else {
      imageStatus.textContent = data.error || 'Image generation failed.';
    }
  } catch {
    imageStatus.textContent = 'Image generation failed.';
  } finally {
    generateImageBtn.disabled = false;
  }
});

function updateVideoBtn() {
  if (!generateVideoBtn) return;
  generateVideoBtn.textContent = currentDraft?.imageUrl
    ? 'Animate image → video'
    : 'Generate video';
}

generateVideoBtn.addEventListener('click', async () => {
  if (!currentDraft) {
    showStatus('Generate a draft first.', true);
    return;
  }

  const hasImage = Boolean(currentDraft.imageUrl);
  videoStatus.textContent = hasImage
    ? 'Animating your Leonardo image — this takes 30–60 seconds...'
    : 'Generating video — this takes 30–60 seconds...';
  videoZone.classList.remove('hidden');
  generateVideoBtn.disabled = true;

  try {
    const response = await fetch(`${API_URL}/video/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        scenario: currentDraft.scenario,
        contentType: currentDraft.contentType,
        imageUrl: currentDraft.imageUrl || null,
      }),
    });

    const data = await response.json();

    if (data.videoUrl) {
      currentDraft.videoUrl = data.videoUrl;
      generatedVideo.src = data.videoUrl;
      videoStatus.textContent = 'Video ready.';
    } else {
      videoStatus.textContent = data.error || 'Video generation failed.';
    }
  } catch {
    videoStatus.textContent = 'Could not reach the API.';
  } finally {
    generateVideoBtn.disabled = false;
  }
});

queueDraftBtn.addEventListener('click', () => {
  if (!currentDraft) {
    showStatus('Generate a draft first.', true);
    return;
  }

  const drafts = JSON.parse(localStorage.getItem('pendingDrafts') || '[]');
  drafts.push({ ...currentDraft, queuedAt: new Date().toISOString() });
  localStorage.setItem('pendingDrafts', JSON.stringify(drafts));
  showStatus('Draft queued for approval.');
});

healthBtn.addEventListener('click', checkHealth);
checkHealth();
