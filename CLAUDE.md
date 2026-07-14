# Marcus AI — CLAUDE.md

## Project Overview

**Marcus AI** is a local MVP for an AI influencer content workflow built around a fictional dating/lifestyle persona named **Marcus** — a confident, sharp-dressed man in his early 30s with big city energy. The system generates social media content in Marcus's voice across five niche categories (style advice, pick-up lines, dinner conversation, red flags, and flirting), routes drafts through a human approval queue, schedules approved posts, and displays them in a content calendar.

**GitHub:** [github.com/robe723-crypto/Marcus_AI](https://github.com/robe723-crypto/Marcus_AI)

The project was bootstrapped in a GitHub Copilot session, then rebuilt and extended with Claude Code to pivot from generic fashion content to a focused dating/lifestyle AI influencer.

---

## Character Config

Marcus's personality is defined at the top of [apps/api/app/main.py](apps/api/app/main.py) in the `CHARACTER` dict and `SYSTEM_PROMPT`. Edit these to change the persona — name, voice, niche, and image style — without touching any other code.

```python
CHARACTER = {
    "name": "Marcus",
    "tagline": "Style. Confidence. Presence.",
    "description": "a confident, sharp-dressed man in his early 30s with big city energy",
    "voice": "direct, warm, confident — real talk without being cocky or disrespectful",
    "niche": "men's dating confidence, personal style, and social mastery",
    "image_style": "fashion editorial photography, urban city setting, ...",
}
```

---

## Repository Structure

```
Marcus_AI/                              ← monorepo root
├── .env.example                        ← env vars template (no real keys)
├── .gitignore                          ← excludes .env, .venv, node_modules
├── .github/
│   └── copilot-instructions.md
├── CLAUDE.md                           ← this file
├── README.md
├── package.json                        ← pnpm workspace root
├── pnpm-workspace.yaml
└── apps/
    ├── api/                            ← FastAPI backend (Python)
    │   ├── pyproject.toml
    │   ├── requirements.txt
    │   └── app/
    │       ├── __init__.py
    │       └── main.py                 ← single-file API (persona + endpoints)
    └── web/                            ← Frontend
        ├── package.json                ← Next.js 14 (scaffold only)
        ├── app/                        ← Next.js App Router (draft gen only)
        │   ├── layout.tsx
        │   ├── page.tsx
        │   └── globals.css
        ├── index.html                  ← ✅ Draft studio (workflow entry)
        ├── script.js
        ├── approval.html               ← ✅ Approval queue
        ├── approval.js
        ├── approval-dashboard.html     ← redirect landing page
        ├── publish.html                ← ✅ Publish / schedule dashboard
        ├── publish.js
        ├── calendar.html               ← ✅ Content calendar
        ├── calendar.js
        └── styles.css                  ← shared styles
```

> The **plain HTML files** are the fully working workflow UI. The **Next.js app** (`app/page.tsx`) is a scaffold — draft generation only, no approval/scheduling/calendar.

---

## Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Backend API | FastAPI 0.111 + Python 3.11 | `uvicorn` dev server |
| Validation | Pydantic v2 | request/response models |
| AI Content | Anthropic Claude (`claude-sonnet-4-6`) | falls back to Marcus-voiced mock if no key |
| AI Images | Leonardo.ai REST API | returns `null` if no key |
| Env loading | `python-dotenv` | reads `apps/api/.env` |
| Frontend | Plain HTML + vanilla JS | served via `python -m http.server` |
| Frontend scaffold | Next.js 14, React 18, TypeScript | partial — not the active UI |
| State persistence | Browser `localStorage` | no database yet |
| Package manager | pnpm 9 (workspace) | |

---

## Content Types

| Key | Label | What Marcus posts about |
|---|---|---|
| `style` | Style & Outfit Advice | What to wear, how to dress with intention |
| `openers` | Pick-Up Lines & Openers | Confident, natural first moves |
| `dinner` | Dinner Date Conversation | Topics, flow, what to avoid |
| `redflags` | Spotting Red Flags | What to watch for, how to respond |
| `flirting` | Flirting & Confidence | Body language, presence, genuine charm |

---

## Draft Data Model

Every draft flowing through the pipeline:

```js
{
  contentType: string,          // "style" | "openers" | "dinner" | "redflags" | "flirting"
  contentTypeLabel: string,     // human-readable label
  scenario: string,             // e.g. "first date at a rooftop bar"
  platform: string,             // "Instagram" | "TikTok" | "YouTube Shorts"
  hooks: string[],              // 5 attention-grabbing openers
  caption: string,              // post caption in Marcus's voice
  videoScript: string,          // 30–60 second video script
  engagementPrompts: string[],  // 3 questions for followers
  imagePrompt: string,          // what gets sent to Leonardo.ai
  imageUrl: string | null,      // generated image URL (null until generated)
  generatedByAI: boolean,       // true if Claude was used, false if mock
  queuedAt: string,             // ISO timestamp
}
```

Approved drafts add `status: "approved"` and `approvedAt`.
Scheduled drafts add `publishDate` and `scheduledAt`.

---

## localStorage Keys

| Key | Written by | Read by |
|---|---|---|
| `pendingDrafts` | `script.js` (Queue button) | `approval.js` |
| `approvedDrafts` | `approval.js` (Approve action) | `publish.js` |
| `rejectedDrafts` | `approval.js` (Reject action) | not displayed yet |
| `scheduledDrafts` | `publish.js` (Schedule action) | `calendar.js` |

---

## API Endpoints

**Base URL:** `http://127.0.0.1:8000`

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Status + which integrations are active |
| `GET` | `/character` | Returns Marcus's character config |
| `POST` | `/content/generate` | Generate draft (Claude or mock fallback) |
| `POST` | `/image/generate` | Generate image via Leonardo.ai |

### `GET /health` response
```json
{
  "status": "ok",
  "character": "Marcus",
  "claude_enabled": true,
  "leonardo_enabled": false
}
```

### `POST /content/generate`
Request:
```json
{ "contentType": "style", "scenario": "first date at a wine bar", "platform": "Instagram" }
```
Response:
```json
{
  "hooks": ["...", "...", "...", "...", "..."],
  "caption": "...",
  "videoScript": "...",
  "engagementPrompts": ["...", "...", "..."],
  "imagePrompt": "Marcus, a stylish confident man...",
  "generatedByAI": true
}
```

### `POST /image/generate`
Request:
```json
{ "scenario": "first date at a wine bar", "contentType": "style" }
```
Response:
```json
{ "imageUrl": "https://...", "imagePrompt": "...", "generatedByAI": true }
```
Returns `imageUrl: null` if `LEONARDO_API_KEY` is not set.

---

## Full Workflow Diagram

```mermaid
flowchart TD
    A([Open index.html]) --> B[Select content type + scenario + platform]
    B --> C[POST /content/generate]
    C --> D{Claude available?}
    D -- yes --> E[Claude generates in Marcus voice]
    D -- no --> F[Mock content in Marcus voice]
    E --> G[Display hooks, caption, script, prompts]
    F --> G

    G --> H{Want an image?}
    H -- yes --> I[POST /image/generate]
    I --> J{Leonardo key set?}
    J -- yes --> K[Leonardo generates character image]
    J -- no --> L[imageUrl = null]
    K --> M[Show image in studio]
    L --> M

    M --> N[Click Queue for approval]
    N --> O[(localStorage: pendingDrafts)]

    O --> P([Open approval.html])
    P --> Q[Load pending drafts with images]
    Q --> R{Review card}
    R -- Edit caption/script --> S[Save edits]
    S --> R
    R -- Reject --> T[(localStorage: rejectedDrafts)]
    R -- Approve --> U[(localStorage: approvedDrafts)]

    U --> V([Open publish.html])
    V --> W[Pick publish date]
    W --> X[Click Schedule post]
    X --> Y[(localStorage: scheduledDrafts)]
    Y --> Z[Remove from approvedDrafts]

    Y --> AA([Open calendar.html])
    AA --> BB[Posts sorted by date with images]
```

---

## Page Navigation Map

```mermaid
graph LR
    IDX[index.html<br/>Draft Studio]
    APR[approval.html<br/>Approval Queue]
    PUB[publish.html<br/>Publish Dashboard]
    CAL[calendar.html<br/>Calendar]

    IDX -- "Open queue" --> APR
    APR -- "Publish dashboard" --> PUB
    APR -- "Back to studio" --> IDX
    PUB -- "View calendar" --> CAL
    PUB -- "Approval queue" --> APR
    PUB -- "Back to studio" --> IDX
    CAL -- "Publish dashboard" --> PUB
    CAL -- "Approval queue" --> APR
    CAL -- "Back to studio" --> IDX
```

---

## Draft Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Generated : POST /content/generate
    Generated --> ImageAdded : POST /image/generate (optional)
    Generated --> Pending : Queue for approval
    ImageAdded --> Pending : Queue for approval
    Pending --> Pending : Edit caption or script
    Pending --> Approved : Approve
    Pending --> Rejected : Reject
    Approved --> Scheduled : Pick date + Schedule
    Scheduled --> [*] : Visible in calendar
    Rejected --> [*] : Stored, no UI yet
```

---

## Component Responsibility Map

```mermaid
graph TB
    subgraph Backend [FastAPI — apps/api/app/main.py]
        H[GET /health]
        CH[GET /character]
        G[POST /content/generate<br/>Claude or mock]
        IG[POST /image/generate<br/>Leonardo.ai]
    end

    subgraph Studio [Draft Studio — index.html + script.js]
        F1[Form: contentType + scenario + platform]
        F2[Fetch /content/generate]
        F3[Display draft]
        F4[Fetch /image/generate]
        F5[Show image]
        F6[Queue to localStorage]
    end

    subgraph Queue [Approval — approval.html + approval.js]
        Q1[Load pendingDrafts + images]
        Q2[Inline edit caption/script]
        Q3[Approve → approvedDrafts]
        Q4[Reject → rejectedDrafts]
    end

    subgraph Publisher [Publish — publish.html + publish.js]
        P1[Load approvedDrafts + images]
        P2[Date picker]
        P3[Schedule → scheduledDrafts]
    end

    subgraph Cal [Calendar — calendar.html + calendar.js]
        C1[Load scheduledDrafts]
        C2[Sort by publishDate]
        C3[Render cards with images]
    end

    F2 --> G
    F4 --> IG
    F6 --> Q1
    Q3 --> P1
    P3 --> C1
```

---

## Environment Variables

Stored in `apps/api/.env` (never committed — excluded by `.gitignore`).

| Variable | Required | Where to get it |
|---|---|---|
| `ANTHROPIC_API_KEY` | Optional | [console.anthropic.com](https://console.anthropic.com) |
| `LEONARDO_API_KEY` | Optional | app.leonardo.ai → API Access |

Both keys are optional. The app runs fully on mock content without them. Adding each key upgrades that layer to real AI.

---

## Running Locally

### 1. Set up environment
```bash
cd apps/api
cp ../../.env.example .env
# Edit .env and add your API keys
pip install -r requirements.txt
```

### 2. Start the API
```bash
uvicorn app.main:app --reload
# Runs on http://127.0.0.1:8000
```

### 3. Serve the frontend
```bash
cd apps/web
python -m http.server 3000
# Open http://localhost:3000/index.html
```

### 4. Verify
Click **Check API** in the studio. You should see:
```
API online — ✓ Claude · ✓ Leonardo
```
(or `○` for any key not yet set)

---

## Git Workflow

```bash
git add .
git commit -m "your message"
git push
```

Remote: `git@github.com:robe723-crypto/Marcus_AI.git`
Branch: `main`

---

## Known Gaps & Next Steps

| Area | Current State | Next Step |
|---|---|---|
| Images | Leonardo.ai integration wired | Train a custom Leonardo model on Marcus's face for character consistency |
| Storage | `localStorage` only | SQLite or PostgreSQL for persistence across devices |
| Approval | Client-side only | Server-side queue with user auth |
| Calendar | Flat list sorted by date | Weekly grid, drag-and-drop rescheduling |
| Publishing | Manual (user copies content) | Connect to Instagram Graph API / TikTok API |
| Analytics | Not built | Engagement tracking per post |
| Rejected drafts | Stored but no UI | Add a rejected drafts view with restore option |
| Next.js parity | Draft generation only | Port full workflow to Next.js app |
| CORS | `allow_origins=["*"]` | Lock to specific origins before production |

---

## Phase Roadmap

- [x] Phase 1 — Content workflow (generate → approve → schedule → calendar)
- [x] Phase 2 — Marcus persona + Claude/Leonardo.ai integration
- [ ] Phase 3 — Character image consistency (Leonardo custom model)
- [ ] Phase 4 — Real social media publishing (Instagram/TikTok APIs)
- [ ] Phase 5 — Persistent backend storage + user auth
- [ ] Phase 6 — Analytics dashboard
