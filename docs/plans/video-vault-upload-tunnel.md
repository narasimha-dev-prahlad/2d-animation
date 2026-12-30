---
title: "Video Vault Upload Tunnel — Plan"
status: done
date: 2026-12-30
project: 2d-animation
prd: docs/plans/video-vault-upload-tunnel-prd.md
---

# Plan — Video Vault Upload Tunnel

| Step | Action | Verification |
|---|---|---|
| 1 | PRD + this plan | Files exist, frontmatter valid |
| 2 | `video-vault/server.ts` (dependency-free Bun, port 8911, 0.0.0.0): health, list, chunked upload create/PUT chunk/complete/abort, rename, delete, download, range stream; name safety + disk guard | `bun build` parse check; curl CRUD suite |
| 3 | `video-vault/index.html`: dropzone, queue+progress, search list, copy/rename/replace/delete/download/preview | Manual curl + browser QA at 375px |
| 4 | `videos/.gitkeep`, `.gitignore` vault block, `AGENTS.md` layout row + section | `git status` clean of media |
| 5 | Start server (setsid nohup), tunnel `2dvid.advancequiz.cloud` ingress before catch-all + DNS route, restart cloudflared-mcp-router | HTTP 200 on localhost, LAN IP, tunnel |
| 6 | Review wave (reviewer/verifier subagents), fix, set status done | Findings addressed, tests pass |
