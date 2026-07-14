# StylePilot AI — CLAUDE.md

## Project Overview

**StylePilot AI** is a local MVP for an AI influencer content workflow. It lets a creator generate fashion/style content drafts, route them through a human approval queue, schedule approved posts, and view the schedule in a calendar.

The name "StylePilot AI" comes from the mock backend persona used in generated scripts (`"Hey, it's StylePilot AI..."`). The project was bootstrapped in a GitHub Copilot session and extended with Claude Code.

---

## Repository Structure

```
something/                          ← monorepo root
├── .env.example                    ← env vars template
├── .github/
│   └── copilot-instructions.md     ← Copilot session checklist
├── package.json                    ← pnpm workspace root
├── pnpm-workspace.yaml
├── README.md
└── apps/
    ├── api/                        ← FastAPI backend (Python)
    │   ├── pyproject.toml
    │   ├── requirements.txt
    │   └── app/
    │       ├── __init__.py
    │       └── main.py             ← single-file API
    └── web/                        ← Frontend (dual: Next.js scaffold + plain HTML)
        ├── package.json            ← Next.js 14 app
        ├── next.config.mjs
        ├── tsconfig.json
        ├── .eslintrc.json
        ├── app/                    ← Next.js App Router (scaffold only)
        │   ├── layout.tsx
        │   ├── page.tsx            ← draft studio, generation only
        │   └── globals.css
        ├── index.html              ← ✅ Draft studio (full workflow entry)
        ├── script.js               ← JS for index.html
        ├── approval.html           ← ✅ Approval queue
        ├── approval.js
        ├── approval-dashboard.html ← lightweight redirect landing page
        ├── publish.html            ← ✅ Publish / schedule dashboard
        ├── publish.js
        ├── calendar.html           ← ✅ Calendar view of scheduled posts
        ├── calendar.js
        └── styles.css              ← shared styles for all HTML pages
```

> **Important:** Two frontends coexist in `apps/web/`.
> - The **plain HTML files** (`index.html`, `approval.html`, `publish.html`, `calendar.html`) are the **fully working workflow UI** served via Python's `http.server`.
> - The **Next.js app** (`app/page.tsx`) is a scaffold with a creator workspace UI that only supports draft generation — approval, scheduling, and calendar are not yet wired up there.

---

## Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Backend API | FastAPI 0.111 + Python 3.11 | `uvicorn` dev server |
| Validation | Pydantic v2 | request/response models |
| Frontend (working) | Plain HTML + vanilla JS | served via `python -m http.server` |
| Frontend (scaffold) | Next.js 14, React 18, TypeScript | `app/page.tsx` only |
| State persistence | Browser `localStorage` | no database yet |
| Package manager | pnpm 9 (workspace) | |
| Python env | `.venv` (Python 3.9 in venv, 3.11 required by pyproject) | |

---

## Content Data Model

Every draft flowing through the pipeline carries this shape:

```js
{
  topic: string,             // e.g. "oversized blazer"
  platform: string,          // "Instagram" | "TikTok" | "YouTube Shorts"
  hooks: string[],           // 5 attention-grabbing openers
  caption: string,           // post caption
  videoScript: string,       // short-form video script
  engagementPrompts: string[] // 3 audience questions
}
```

Scheduled drafts add:
```js
{
  ...draft,
  status: "approved",
  publishDate: string        // ISO date from <input type="date">
}
```

---

## localStorage Keys

| Key | Populated by | Consumed by |
|---|---|---|
| `pendingDrafts` | `script.js` (queue button) | `approval.js` |
| `approvedDrafts` | `approval.js` (approve action) | `publish.js` |
| `rejectedDrafts` | `approval.js` (reject action) | not consumed yet |
| `scheduledDrafts` | `publish.js` (schedule action) | `calendar.js` |

---

## API Endpoints

**Base URL:** `http://127.0.0.1:8000`

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Returns `{"status": "ok"}` |
| POST | `/content/generate` | Returns mock draft from topic + platform |

### `POST /content/generate`

Request:
```json
{ "topic": "string", "platform": "string" }
```

Response:
```json
{
  "hooks": ["string", ...],
  "caption": "string",
  "videoScript": "string",
  "engagementPrompts": ["string", ...]
}
```

The backend currently uses **template string interpolation** — no LLM is called. The `topic` and `platform` values are injected directly into fixed copy templates.

---

## Full Workflow Diagram

```mermaid
flowchart TD
    A([Creator opens index.html]) --> B[Enter topic + platform]
    B --> C[POST /content/generate]
    C --> D{API responds}
    D -- success --> E[Display: hooks, caption, script, prompts]
    D -- error --> F[Show error status]
    E --> G[Click 'Queue for approval']
    G --> H[(localStorage: pendingDrafts)]

    H --> I([Open approval.html])
    I --> J[Load pending drafts]
    J --> K{Review draft card}
    K -- Edit caption/script --> L[Save edits → update pendingDrafts]
    L --> K
    K -- Reject --> M[(localStorage: rejectedDrafts)]
    K -- Approve --> N[(localStorage: approvedDrafts)]

    N --> O([Open publish.html])
    O --> P[Load approved drafts]
    P --> Q[Pick publish date]
    Q --> R[Click Schedule]
    R --> S[(localStorage: scheduledDrafts)]
    S --> S2[Remove from approvedDrafts]

    S --> T([Open calendar.html])
    T --> U[Load scheduledDrafts sorted by date]
    U --> V[Render calendar cards]
```

---

## Page Navigation Map

```mermaid
graph LR
    IDX[index.html<br/>Draft Studio]
    APR[approval.html<br/>Approval Queue]
    PUB[publish.html<br/>Publish Dashboard]
    CAL[calendar.html<br/>Calendar View]
    APRD[approval-dashboard.html<br/>Landing redirect]

    IDX -- "Open approval queue" --> APR
    APR -- "Publish dashboard" --> PUB
    APR -- "Back to creator" --> IDX
    PUB -- "View calendar" --> CAL
    PUB -- "Back to approval" --> APR
    PUB -- "Back to creator" --> IDX
    CAL -- "Publish dashboard" --> PUB
    CAL -- "Back to approval" --> APR
    CAL -- "Back to creator" --> IDX
    APRD -- "Open queue button" --> APR
```

---

## State Machine: Draft Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Generated : POST /content/generate
    Generated --> Pending : "Queue for approval" clicked
    Pending --> Pending : Edit + Save
    Pending --> Approved : Approve clicked
    Pending --> Rejected : Reject clicked
    Approved --> Scheduled : Schedule with date
    Scheduled --> [*] : Shown in calendar
    Rejected --> [*] : Stored (no further action yet)
```

---

## Component Responsibility Map

```mermaid
graph TB
    subgraph Backend [FastAPI — apps/api/app/main.py]
        H[GET /health]
        G[POST /content/generate]
    end

    subgraph Studio [Draft Studio — index.html + script.js]
        F1[Form: topic + platform]
        F2[Fetch /content/generate]
        F3[Display draft sections]
        F4[Queue to localStorage]
    end

    subgraph Queue [Approval Queue — approval.html + approval.js]
        Q1[Load pendingDrafts]
        Q2[Inline edit caption/script]
        Q3[Save edits back]
        Q4[Approve → move to approvedDrafts]
        Q5[Reject → move to rejectedDrafts]
    end

    subgraph Publisher [Publish Dashboard — publish.html + publish.js]
        P1[Load approvedDrafts]
        P2[Date picker per draft]
        P3[Schedule → scheduledDrafts]
        P4[Remove from approvedDrafts]
    end

    subgraph Cal [Calendar — calendar.html + calendar.js]
        C1[Load scheduledDrafts]
        C2[Sort by publishDate]
        C3[Render cards]
    end

    F2 --> G
    F4 --> Q1
    Q4 --> P1
    P3 --> C1
```

---

## Running Locally

### 1. Start the API

```bash
cd apps/api
source ../../.venv/bin/activate   # or create: python -m venv .venv && pip install -r requirements.txt
uvicorn app.main:app --reload
# API runs on http://127.0.0.1:8000
```

### 2. Serve the static HTML frontend

```bash
cd apps/web
python -m http.server 3000
# Open http://localhost:3000/index.html
```

### 3. (Optional) Run Next.js scaffold

```bash
pnpm install
pnpm --filter web dev
# Opens http://localhost:3000 — draft generation only, no approval/scheduling
```

---

## Known Gaps & Planned Enhancements

| Area | Current State | Next Step |
|---|---|---|
| Content generation | Template strings, no LLM | Wire up Anthropic API (`claude-sonnet-4-6`) |
| Storage | `localStorage` only | PostgreSQL or SQLite backend |
| Approval | Client-side, browser-only | Server-side queue with user auth |
| Calendar | Flat list sorted by date | Weekly grid layout with drag-and-drop |
| Analytics | Static placeholder in Next.js page | Real engagement tracking |
| Rejected drafts | Written to `rejectedDrafts` key | UI to view/restore rejected items |
| Next.js parity | Only draft generation | Port approval, scheduling, calendar pages |
| Platform handling | Cosmetic label only | Platform-specific formatting rules |
| CORS | `allow_origins=["*"]` | Lock down to specific origins before production |

---

## Phase 1 Goals (from README)

- [x] Generate content drafts from topics
- [x] Review and approve content in a dashboard
- [x] Schedule approved posts
- [ ] Track basic engagement analytics
