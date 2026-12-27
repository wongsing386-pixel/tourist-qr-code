import json
import os
import urllib.error
import urllib.parse
import urllib.request

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
SUPABASE_BUCKET = os.environ.get("SUPABASE_BUCKET", "place-images").strip() or "place-images"


def is_enabled() -> bool:
    return bool(SUPABASE_URL and SUPABASE_KEY)


def _request(method: str, path: str, data=None, headers=None, raw_bytes: bytes = None):
    url = f"{SUPABASE_URL}{path}"
    req_headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
    }
    if headers:
        req_headers.update(headers)

    body = None
    if raw_bytes is not None:
        body = raw_bytes
    elif data is not None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")

    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
            if not raw:
                return None
            ctype = resp.headers.get("Content-Type", "")
            if "application/json" in ctype:
                return json.loads(raw.decode("utf-8"))
            return raw
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Supabase HTTP {e.code} on {method} {path}: {err_body}") from e


def rest_get(table: str, query: str = ""):
    path = f"/rest/v1/{table}"
    if query:
        path += f"?{query}"
    return _request("GET", path) or []


def rest_insert(table: str, payload: dict):
    rows = _request(
        "POST",
        f"/rest/v1/{table}",
        data=payload,
        headers={"Prefer": "return=representation"},
    )
    return rows[0] if isinstance(rows, list) and rows else rows


def rest_update(table: str, match_query: str, payload: dict):
    rows = _request(
        "PATCH",
        f"/rest/v1/{table}?{match_query}",
        data=payload,
        headers={"Prefer": "return=representation"},
    )
    return rows[0] if isinstance(rows, list) and rows else None


def rest_delete(table: str, match_query: str):
    rows = _request(
        "DELETE",
        f"/rest/v1/{table}?{match_query}",
        headers={"Prefer": "return=representation"},
    )
    return rows if isinstance(rows, list) else []


def storage_upload(object_path: str, payload: bytes, content_type: str) -> str:
    encoded_path = urllib.parse.quote(object_path.lstrip("/"))
    _request(
        "POST",
        f"/storage/v1/object/{SUPABASE_BUCKET}/{encoded_path}",
        raw_bytes=payload,
        headers={
            "Content-Type": content_type or "application/octet-stream",
            "x-upsert": "true",
        },
    )
    return f"{SUPABASE_URL}/storage/v1/object/public/{SUPABASE_BUCKET}/{encoded_path}"


def storage_delete_by_public_url(public_url: str):
    prefix = f"{SUPABASE_URL}/storage/v1/object/public/{SUPABASE_BUCKET}/"
    if not public_url.startswith(prefix):
        return
    object_path = public_url[len(prefix):]
    try:
        _request(
            "DELETE",
            f"/storage/v1/object/{SUPABASE_BUCKET}/{object_path}",
        )
    except Exception:
        pass
