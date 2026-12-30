---
title: "Video Vault Upload Tunnel"
status: done
date: 2026-12-30
project: 2d-animation
spec: "User request 2026-12-30 (Bengali): tunnel + Wi-Fi URL file vault for videos folder with upload, list, copy filename, rename/edit, replace/update, delete, download"
---

# PRD — Video Vault Upload Tunnel

## Problem
Videos rendered by this studio live scattered in `work-*/final.mp4` and loose root files. The user needs one place to drop a file from a phone or PC, see every uploaded file name, copy a name for later scripts, and rename/replace/delete/download without terminal access — reachable over local Wi-Fi and over the internet via tunnel.

## Goal
A local web vault scoped to one folder, `videos/` at repo root, served on port 8911 and published at `https://2dvid.advancequiz.cloud` plus the current LAN IP.

## Users / triggers
Owner, from phone on same Wi-Fi or from anywhere via tunnel URL. No login (explicit user choice, 2026-12-30). Any file type allowed (explicit user choice). Existing root/work files are out of scope (explicit user choice: new uploads only).

## Requirements
1. Upload any file (drag-drop, picker, multiple) into `videos/` with original name; duplicate name returns 409 unless overwrite/replace chosen.
2. Chunked upload at 16 MB parts so large files work through the Cloudflare tunnel (~100 MB per-request ceiling on free zones) and over LAN, with per-file progress and cancel.
3. List all files in `videos/` with name, size, modified time, and search filter.
4. Copy filename (and full path) per row, one tap, works on non-secure LAN http via fallback.
5. Rename in place (Picasso-free: inline edit, collision rejected).
6. Replace file content under the same name (explicit per-row action, atomic via temp assemble + rename).
7. Delete with confirm; download as attachment; inline preview for known media types with Range streaming.
8. Path safety: flat names only, no slash/NUL/leading dot/control chars, symlink escape rejected, `.uploads/` temp area hidden from list and from file endpoints.
9. Disk guard: uploads rejected when free space would fall below a 512 MB floor (host disk 98% full at build time).
10. Three delivery links (localhost, current LAN IP, tunnel) verified HTTP 200 before handover.

## Non-goals
Login/auth (rejected by user), subfolders, thumbnails, resuming after browser close, importing existing loose/work MP4s, serving anything outside `videos/`.

## Success criteria
- Small file and >100 MB file upload complete via tunnel intact (size + spot byte check).
- Rename, replace, delete, download, copy-name, preview-seek all work at 375 px and desktop widths.
- Traversal attempt (`../`, encoded) rejected; no file ever appears half-written in `videos/`.
- `git status` shows no uploaded media tracked.

## Ambition pass (Must / Should / Could / Won't)
- Must: requirements 1–10. Should: stale `.uploads` cleanup on startup. Could: thumbnails, subfolders, PIN login (rejected outright per user choice — recorded so a future request can revisit). Won't: edit engine files, touch existing films, third-party file hosts.
