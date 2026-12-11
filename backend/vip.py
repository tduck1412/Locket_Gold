"""User allowlist registry for the Tduc FastAPI backend.

Manages which usernames are permitted to use the backend image endpoints.

Persistence order:
1. Cloudflare Workers KV (namespace ``tduc-locket-vip``, auto-discovered or
   auto-created under ``CF_ACCOUNT_ID`` using ``CF_KV_TOKEN`` or ``CF_API_TOKEN``)
   — permanent across Render restarts and redeploys.
2. Local JSON file in ``DATA_DIR/vip_users.json`` + env seed —
   immediate fallback when KV credentials are not configured yet.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from .gemini import _no_redirect_opener

CF_HOST = "api.cloudflare.com"
ACCOUNT_RE = re.compile(r"[a-f0-9]{32}")
USER_RE = re.compile(r"[a-z0-9._]{2,40}")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
KV_TITLE = "tduc-locket-vip"
KV_KEY = "vip_users"
VN_TZ = dt.timezone(dt.timedelta(hours=7))


class VipError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def normalize_username(raw) -> str:
    if not isinstance(raw, str):
        return ""
    s = raw.strip().lstrip("@").lower()
    return s if USER_RE.fullmatch(s) else ""


def today_vn() -> str:
    return dt.datetime.now(VN_TZ).strftime("%Y-%m-%d")


def is_entry_active(entry: dict, today: str | None = None) -> bool:
    exp = entry.get("expiresAt")
    if not exp:
        return True
    return str(exp) >= (today or today_vn())


class VipStore:
    def __init__(self, data_dir: str | Path, *, cf_account_id: str = "", cf_token: str = "",
                 cf_namespace_id: str = "", env_usernames: str = "", sync_ttl: float = 30.0):
        self.file_path = Path(data_dir).resolve() / "vip_users.json"
        self.cf_account_id = (cf_account_id or "").strip().lower()
        self.cf_token = (cf_token or "").strip()
        self.cf_namespace_id = (cf_namespace_id or "").strip()
        self.sync_ttl = sync_ttl
        self._lock = threading.Lock()
        self._users: dict[str, dict] = {}
        self._loaded = False
        self._last_sync = 0.0
        self._storage_mode = "local"
        self._storage_note = "Chưa cấu hình Cloudflare KV."
        self._env_users = {u for part in (env_usernames or "").split(",") if (u := normalize_username(part))}

    def _kv_configured(self) -> bool:
        return bool(ACCOUNT_RE.fullmatch(self.cf_account_id) and self.cf_token)

    def _cf_req(self, method: str, path: str, body: bytes | None = None, ctype: str = "application/json",
                timeout: float = 8.0) -> tuple[int, bytes]:
        req = urllib.request.Request(
            f"https://{CF_HOST}/client/v4/accounts/{self.cf_account_id}{path}",
            data=body,
            headers={"Authorization": f"Bearer {self.cf_token}", "Content-Type": ctype},
            method=method,
        )
        try:
            with _no_redirect_opener().open(req, timeout=timeout) as res:
                return res.status, res.read(1_000_000)
        except urllib.error.HTTPError as e:
            return e.code, e.read(65536)

    def _ensure_namespace(self) -> str | None:
        if self.cf_namespace_id:
            return self.cf_namespace_id
        if not self._kv_configured():
            return None
        try:
            st, raw = self._cf_req("GET", "/storage/kv/namespaces?per_page=100")
            if st == 200:
                for ns in json.loads(raw).get("result") or []:
                    if ns.get("title") == KV_TITLE and ns.get("id"):
                        self.cf_namespace_id = str(ns["id"])
                        return self.cf_namespace_id
                st2, raw2 = self._cf_req("POST", "/storage/kv/namespaces",
                                         json.dumps({"title": KV_TITLE}).encode("utf-8"))
                if st2 in (200, 201):
                    ns_id = (json.loads(raw2).get("result") or {}).get("id")
                    if ns_id:
                        self.cf_namespace_id = str(ns_id)
                        return self.cf_namespace_id
            if st in (401, 403):
                self._storage_mode = "local"
                self._storage_note = ("Token Cloudflare chưa có quyền Workers KV Storage: Edit. "
                                      "Vào Cloudflare → API Tokens sửa token thêm quyền Workers KV Storage (Edit) "
                                      "(hoặc đặt biến CF_KV_TOKEN) để lưu danh sách người dùng vĩnh viễn.")
                return None
            self._storage_mode = "local"
            self._storage_note = f"Không kết nối được Cloudflare KV (HTTP {st}); đang dùng bộ nhớ tạm trên Render."
        except Exception:
            self._storage_mode = "local"
            self._storage_note = "Không kết nối được Cloudflare KV; đang dùng bộ nhớ tạm trên Render."
        return None

    def _parse_entries(self, items) -> dict[str, dict]:
        out: dict[str, dict] = {}
        if not isinstance(items, list):
            return out
        for it in items:
            if isinstance(it, str):
                u = normalize_username(it)
                if u:
                    out[u] = {"username": u, "note": "", "addedAt": today_vn(), "expiresAt": None}
            elif isinstance(it, dict):
                u = normalize_username(it.get("username", ""))
                if not u:
                    continue
                exp = it.get("expiresAt")
                exp = str(exp).strip() if isinstance(exp, str) and DATE_RE.fullmatch(exp.strip()) else None
                out[u] = {
                    "username": u,
                    "note": str(it.get("note") or "").strip()[:80],
                    "addedAt": str(it.get("addedAt") or today_vn())[:24],
                    "expiresAt": exp,
                }
        return out

    def _read_local(self) -> dict[str, dict]:
        try:
            data = json.loads(self.file_path.read_text(encoding="utf-8"))
            return self._parse_entries(data.get("users", data) if isinstance(data, dict) else data)
        except (OSError, ValueError):
            return {}

    def _write_local(self, users: dict[str, dict]) -> None:
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            payload = json.dumps({"users": list(users.values())}, ensure_ascii=False, indent=2)
            self.file_path.write_text(payload, encoding="utf-8")
        except OSError:
            pass

    def _merge_env(self, users: dict[str, dict]) -> dict[str, dict]:
        for u in sorted(self._env_users):
            users.setdefault(u, {"username": u, "note": "ALLOWED_USERNAMES (env)", "addedAt": today_vn(), "expiresAt": None})
        return users

    def _sync_locked(self, force: bool = False) -> None:
        now = time.monotonic()
        if self._loaded and not force and (now - self._last_sync < self.sync_ttl):
            return
        self._last_sync = now
        if not self._loaded:
            self._users = self._merge_env(self._read_local())
            self._loaded = True
            if not self._kv_configured():
                self._storage_mode = "local"
                self._storage_note = ("Đang lưu trên Render (thêm CF_ACCOUNT_ID + CF_API_TOKEN có quyền "
                                      "Workers KV Storage: Edit để lưu vĩnh viễn).")
        ns_id = self._ensure_namespace()
        if not ns_id:
            return
        try:
            st, raw = self._cf_req("GET", f"/storage/kv/namespaces/{ns_id}/values/{KV_KEY}")
            if st == 200:
                parsed = json.loads(raw.decode("utf-8"))
                self._users = self._merge_env(self._parse_entries(parsed.get("users", parsed) if isinstance(parsed, dict) else parsed))
                self._write_local(self._users)
                self._storage_mode = "cloudflare_kv"
                self._storage_note = "Đã kết nối Cloudflare KV (lưu vĩnh viễn, không mất khi Render restart)."
            elif st == 404:
                # First run on a fresh KV namespace: push current users up.
                self._push_kv_locked(ns_id)
            elif st in (401, 403):
                self._storage_mode = "local"
                self._storage_note = "Token Cloudflare thiếu quyền Workers KV Storage: Edit."
        except Exception:
            pass

    def _push_kv_locked(self, ns_id: str | None = None) -> None:
        ns = ns_id or self._ensure_namespace()
        if not ns:
            return
        body = json.dumps({"users": list(self._users.values())}, ensure_ascii=False).encode("utf-8")
        try:
            st, _ = self._cf_req("PUT", f"/storage/kv/namespaces/{ns}/values/{KV_KEY}", body)
            if st in (200, 201):
                self._storage_mode = "cloudflare_kv"
                self._storage_note = "Đã đồng bộ Cloudflare KV (lưu vĩnh viễn, không mất khi Render restart)."
            else:
                self._storage_mode = "local"
                self._storage_note = f"Ghi Cloudflare KV thất bại (HTTP {st}); đã lưu tạm trên Render."
        except Exception:
            self._storage_mode = "local"
            self._storage_note = "Ghi Cloudflare KV thất bại; đã lưu tạm trên Render."

    def list_users(self, *, force_sync: bool = False) -> dict:
        with self._lock:
            self._sync_locked(force=force_sync)
            today = today_vn()
            rows = []
            for u in sorted(self._users):
                e = dict(self._users[u])
                e["active"] = is_entry_active(e, today)
                e["fromEnv"] = u in self._env_users
                rows.append(e)
            return {
                "storage": self._storage_mode,
                "storageNote": self._storage_note,
                "count": len(rows),
                "activeCount": sum(1 for r in rows if r["active"]),
                "users": rows,
            }

    def check(self, raw_username: str) -> dict:
        u = normalize_username(raw_username)
        if not u:
            return {"vip": False, "username": "", "expiresAt": None}
        with self._lock:
            self._sync_locked(force=False)
            entry = self._users.get(u)
            if not entry or not is_entry_active(entry):
                return {"vip": False, "username": u, "expiresAt": entry.get("expiresAt") if entry else None}
            return {"vip": True, "username": u, "expiresAt": entry.get("expiresAt")}

    def add(self, raw_username: str, *, note: str = "", expires_at: str | None = None) -> dict:
        u = normalize_username(raw_username)
        if not u:
            raise VipError(400, "invalid_username", "Username không hợp lệ (2–40 ký tự chữ, số, dấu chấm hoặc gạch dưới).")
        exp = None
        if isinstance(expires_at, str) and expires_at.strip():
            s = expires_at.strip()
            if not DATE_RE.fullmatch(s):
                raise VipError(400, "invalid_date", "Ngày hết hạn phải dạng YYYY-MM-DD (hoặc để trống là vĩnh viễn).")
            exp = s
        clean_note = str(note or "").strip()[:80]
        with self._lock:
            self._sync_locked(force=True)
            prev = self._users.get(u, {})
            self._users[u] = {
                "username": u,
                "note": clean_note,
                "addedAt": prev.get("addedAt") or today_vn(),
                "expiresAt": exp,
            }
            self._write_local(self._users)
            self._push_kv_locked()
        return self.list_users()

    def remove(self, raw_username: str) -> dict:
        u = normalize_username(raw_username)
        if not u:
            raise VipError(400, "invalid_username", "Username không hợp lệ.")
        if u in self._env_users:
            raise VipError(400, "env_protected", f"@{u} nằm trong biến môi trường ALLOWED_USERNAMES trên Render; xoá biến đó nếu muốn gỡ.")
        with self._lock:
            self._sync_locked(force=True)
            self._users.pop(u, None)
            self._write_local(self._users)
            self._push_kv_locked()
        return self.list_users()
