# AI Influencer MVP

This repository contains a simple monorepo scaffold for an AI influencer content workflow.

## Structure

- `apps/web` — Next.js frontend dashboard
- `apps/api` — FastAPI backend

## Getting started

1. Install dependencies:
   - `pnpm install`
2. Start the frontend:
   - `pnpm --filter web dev`
3. Start the API:
   - `cd apps/api && uvicorn app.main:app --reload`

## Goals for Phase 1

- Generate content drafts from topics
- Review and approve content in a dashboard
- Schedule approved posts
- Track basic engagement analytics
