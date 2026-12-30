// Video Vault — dependency-free Bun file server scoped to ../videos/.
// No login by explicit user choice (2026-12-30): anyone with the tunnel URL can mutate files.
import { existsSync, linkSync, lstatSync, mkdirSync, openSync, readSync, unlinkSync, writeSync, closeSync, fsyncSync, readdirSync, renameSync, rmSync, statSync, statfsSync, writeFileSync, readFileSync } from "node:fs";
import { join, resolve, dirname } from "node:path";
import { networkInterfaces } from "node:os";

const ROOT = resolve(import.meta.dir, "..");
const VIDEOS = join(ROOT, "videos");
const UPLOADS = join(VIDEOS, ".uploads");
const PORT = Number(process.env.VIDEO_VAULT_PORT ?? 8911);
const CHUNK = 16 * 1024 * 1024;
const DISK_FLOOR = 512 * 1024 * 1024;
const MAX_FILE = 5 * 1024 * 1024 * 1024;
const TUNNEL_URL = "https://2dvid.advancequiz.cloud";
mkdirSync(UPLOADS, { recursive: true });
// Startup cleanup: a restarted server loses every in-flight upload.
for (const e of readdirSync(UPLOADS)) rmSync(join(UPLOADS, e), { recursive: true, force: true });

const assembling = new Set<string>();

// No-login vault: tunnel page may upload via LAN origin, so API is CORS-open by design.
const CORS = { "access-control-allow-origin": "*", "access-control-allow-methods": "GET,POST,PUT,DELETE,OPTIONS", "access-control-allow-headers": "content-type,content-range,range" };
function json(obj: unknown, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "x-content-type-options": "nosniff", "cache-control": "no-store", ...CORS } });
}
function lanIP(): string {
  const nets = Object.entries(networkInterfaces()).flatMap(([name, list]) => (list ?? []).filter(() => !/^(docker|veth|br-)/.test(name))) as { family: string; internal: boolean; address: string }[];
  const pick = (re: RegExp) => nets.find((n) => n.family === "IPv4" && !n.internal && re.test(n.address))?.address;
  return pick(/^192\.168\./) ?? pick(/^10\./) ?? pick(/./) ?? "127.0.0.1";
}
const err = (msg: string, status = 400) => json({ error: msg }, status);

// Flat basename only: any type/unicode file name, but never a path.
function safeName(raw: unknown): string | null {
  if (typeof raw !== "string") return null;
  const name = raw.normalize("NFC");
  if (!name || name !== name.trim() || name.startsWith(".") || name === ".." || name.length > 200) return null;
  if (/[/\\\u0000-\u001f\u007f]/.test(name)) return null;
  if (new TextEncoder().encode(name).length > 255) return null;
  return name;
}
function vaultPath(name: string) {
  const p = resolve(VIDEOS, name);
  if (dirname(p) !== resolve(VIDEOS)) return null;
  return p;
}
function rejectSymlink(p: string) { try { return lstatSync(p).isSymbolicLink(); } catch { return false; } }
function freeBytes(): number | null { try { const s = statfsSync(VIDEOS); return s.bsize * s.bavail; } catch { return null; } }

const TYPES: Record<string, string> = { mp4: "video/mp4", mov: "video/quicktime", webm: "video/webm", m4v: "video/mp4", mp3: "audio/mpeg", wav: "audio/wav", m4a: "audio/mp4", ogg: "audio/ogg", jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", webp: "image/webp", gif: "image/gif", pdf: "application/pdf" };
const extOf = (n: string) => n.slice(n.lastIndexOf(".") + 1).toLowerCase();

function listFiles() {
  return readdirSync(VIDEOS, { withFileTypes: true })
    .filter((d) => d.isFile() && !d.name.startsWith("."))
    .map((d) => { const s = statSync(join(VIDEOS, d.name)); return { name: d.name, size: s.size, modified: s.mtime.toISOString(), type: TYPES[extOf(d.name)] ?? "application/octet-stream" }; })
    .sort((a, b) => b.modified.localeCompare(a.modified));
}
function uploadDir(id: string) {
  if (!/^[0-9a-f-]{36}$/.test(id)) return null;
  const d = join(UPLOADS, id);
  return existsSync(join(d, "meta.json")) ? d : null;
}
type Meta = { name: string; size: number; overwrite: boolean };
const readMeta = (d: string): Meta | null => { try { return JSON.parse(readFileSync(join(d, "meta.json"), "utf8")); } catch { return null; } };

async function handle(req: Request): Promise<Response> {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  const url = new URL(req.url);
  const p = url.pathname;
  const m = req.method;

  if (m === "GET" && p === "/") return new Response(Bun.file(join(import.meta.dir, "index.html")), { headers: { "content-type": "text/html; charset=utf-8", "x-content-type-options": "nosniff", "x-frame-options": "DENY" } });
  if (m === "GET" && p === "/favicon.ico") return new Response(null, { status: 204, headers: CORS });
  if (m === "GET" && p === "/api/health") return json({ ok: true, port: PORT, files: listFiles().length, freeBytes: freeBytes() });
  if (m === "GET" && p === "/api/links") return json({ tunnel: TUNNEL_URL, wifi: `http://${lanIP()}:${PORT}`, local: `http://localhost:${PORT}` });
  if (m === "GET" && p === "/api/files") return json({ files: listFiles() });

  if (m === "POST" && p === "/api/uploads") {
    const body = await req.json().catch(() => null);
    const name = safeName(body?.name);
    const size = Number(body?.size);
    if (!name || !Number.isSafeInteger(size) || size < 0) return err("bad name or size");
    if (size > MAX_FILE) return err("file too large (max 5 GB)", 413);
    const dest = vaultPath(name); if (!dest) return err("bad path");
    if (existsSync(dest) && !body.overwrite) return err("file exists", 409);
    const free = freeBytes();
    if (free !== null && free < size + DISK_FLOOR) return err("not enough disk space", 507);
    const id = crypto.randomUUID();
    const dir = join(UPLOADS, id); mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, "meta.json"), JSON.stringify({ name, size, overwrite: !!body.overwrite } satisfies Meta));
    return json({ uploadId: id, chunkSize: CHUNK }, 201);
  }

  const chunkM = p.match(/^\/api\/uploads\/([^/]+)\/chunks\/(\d+)$/);
  if (m === "PUT" && chunkM) {
    const dir = uploadDir(chunkM[1]); if (!dir) return err("unknown upload", 404);
    const meta = readMeta(dir); if (!meta) return err("corrupt upload", 400);
    const i = Number(chunkM[2]); const start = i * CHUNK;
    if (meta.size === 0 ? i !== 0 : start >= meta.size) return err("chunk out of range");
    const buf = new Uint8Array(await req.arrayBuffer());
    const expected = meta.size === 0 ? 0 : Math.min(CHUNK, meta.size - start);
    if (buf.length !== expected) return err(`chunk size ${buf.length} != ${expected}`);
    const free = freeBytes();
    if (free !== null && free < buf.length + DISK_FLOOR) return err("not enough disk space", 507);
    writeFileSync(join(dir, `chunk-${i}`), buf);
    return new Response(null, { status: 201, headers: CORS });
  }

  const completeM = p.match(/^\/api\/uploads\/([^/]+)\/complete$/);
  if (m === "POST" && completeM) {
    const dir = uploadDir(completeM[1]); if (!dir) return err("unknown upload", 404);
    if (assembling.has(completeM[1])) return err("already assembling", 409);
    assembling.add(completeM[1]);
    try {
      const meta = readMeta(dir); if (!meta) return err("corrupt upload", 400);
      const dest = vaultPath(meta.name); if (!dest) return err("bad path");
      const nChunks = meta.size === 0 ? 0 : Math.ceil(meta.size / CHUNK);
      const assembled = join(dir, "assembled");
      let total = 0;
      const tmp = Buffer.alloc(1024 * 1024);
      const out = openSync(assembled, "w");
      try {
        for (let i = 0; i < nChunks; i++) {
          const cp = join(dir, `chunk-${i}`);
          if (!existsSync(cp)) { rmSync(dir, { recursive: true, force: true }); return err(`missing chunk ${i}`); }
          const fd = openSync(cp, "r");
          try { for (;;) { const r = readSync(fd, tmp, 0, tmp.length, null); if (r === 0) break; writeSync(out, tmp, 0, r); total += r; } }
          finally { closeSync(fd); }
          try { unlinkSync(cp); } catch {} // free chunk space as assembly advances (5 GB peak ~= file size)
        }
        if (total !== meta.size) { rmSync(dir, { recursive: true, force: true }); return err("size mismatch", 400); }
        fsyncSync(out);
      } finally { closeSync(out); }
      if (existsSync(dest) && rejectSymlink(dest)) { rmSync(dir, { recursive: true, force: true }); return err("refusing symlink target"); }
      if (meta.overwrite) renameSync(assembled, dest);
      else { try { linkSync(assembled, dest); } catch { rmSync(dir, { recursive: true, force: true }); return err("file exists", 409); } try { unlinkSync(assembled); } catch {} }
      rmSync(dir, { recursive: true, force: true });
      const s = statSync(dest);
      return json({ name: meta.name, size: s.size, modified: s.mtime.toISOString() }, 201);
    } finally { assembling.delete(completeM[1]); }
  }

  const abortM = p.match(/^\/api\/uploads\/([^/]+)$/);
  if (m === "DELETE" && abortM) {
    const dir = join(UPLOADS, abortM[1]);
    if (/^[0-9a-f-]{36}$/.test(abortM[1])) rmSync(dir, { recursive: true, force: true });
    return new Response(null, { status: 204, headers: CORS });
  }

  if (m === "POST" && p === "/api/rename") {
    const body = await req.json().catch(() => null);
    const from = safeName(body?.from), to = safeName(body?.to);
    if (!from || !to || from === to) return err("bad names");
    const fp = vaultPath(from), tp = vaultPath(to);
    if (!fp || !tp || !existsSync(fp)) return err("not found", 404);
    if (rejectSymlink(fp)) return err("refusing symlink");
    if (existsSync(tp)) return err("file exists", 409);
    try { linkSync(fp, tp); } catch { return err("file exists", 409); }
    try { unlinkSync(fp); } catch {}
    return json({ name: to });
  }

  const nameQ = () => safeName(url.searchParams.get("name"));

  if (m === "DELETE" && p === "/api/file") {
    const name = nameQ(); if (!name) return err("bad name");
    const fp = vaultPath(name); if (!fp || !existsSync(fp)) return err("not found", 404);
    if (rejectSymlink(fp)) return err("refusing symlink");
    try { rmSync(fp); } catch { return err("not found", 404); }
    return new Response(null, { status: 204, headers: CORS });
  }

  if (m === "GET" && (p === "/api/download" || p === "/api/stream")) {
    const name = nameQ(); if (!name) return err("bad name");
    const fp = vaultPath(name); if (!fp || !existsSync(fp)) return err("not found", 404);
    if (rejectSymlink(fp)) return err("refusing symlink");
    const type = TYPES[extOf(name)] ?? "application/octet-stream";
    const inline = p.endsWith("stream") && type !== "application/octet-stream";
    const headers: Record<string, string> = { "content-type": type, "x-content-type-options": "nosniff", "cache-control": "no-store", "content-security-policy": "default-src 'none'; sandbox", ...CORS };
    if (type === "application/pdf") delete headers["content-security-policy"]; // Chromium PDF viewer ignores/is hindered by sandbox CSP
    if (!inline) headers["content-disposition"] = `attachment; filename*=UTF-8''${encodeURIComponent(name)}`;
    return new Response(Bun.file(fp), { headers });
  }

  return err("not found", 404);
}

Bun.serve({
  port: PORT,
  hostname: "0.0.0.0",
  maxRequestBodySize: 32 * 1024 * 1024,
  fetch: (req) => handle(req).catch((e) => { console.error(e); return err("server error", 500); }),
});
console.log(`video-vault listening on http://0.0.0.0:${PORT} (videos: ${VIDEOS})`);
