import json
import mimetypes
import os
import secrets
import socket
import uuid
from email.parser import BytesParser
from email.policy import default as email_policy
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

import db
import supabase_client

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOADS_DIR = db.UPLOADS_DIR

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin1234")

# In-memory session store (cleared on server restart)
SESSIONS = set()

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}
MAX_UPLOAD_BYTES = 12 * 1024 * 1024  # 12 MB


def get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


class TouristQRHandler(BaseHTTPRequestHandler):
    server_version = "TouristQR/1.0"

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {self.address_string()} - {format % args}")

    def send_json(self, status: int, payload: dict, extra_headers=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers:
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, filepath: str, content_type: str = None):
        if not os.path.isfile(filepath):
            self.send_error(404, "File not found")
            return
        if not content_type:
            content_type, _ = mimetypes.guess_type(filepath)
            if not content_type:
                content_type = "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "image/svg+xml"):
            if "charset=" not in content_type:
                content_type += "; charset=utf-8"
        with open(filepath, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return b""
        if length > MAX_UPLOAD_BYTES:
            raise ValueError("Payload too large")
        return self.rfile.read(length)

    def read_json(self) -> dict:
        raw = self.read_body()
        if not raw:
            return {}
        return json.loads(raw.decode("utf-8"))

    def is_authenticated(self) -> bool:
        cookie_header = self.headers.get("Cookie", "")
        if not cookie_header:
            return False
        cookie = SimpleCookie()
        cookie.load(cookie_header)
        morsel = cookie.get("qr_admin_session")
        if not morsel:
            return False
        return morsel.value in SESSIONS

    def require_auth(self) -> bool:
        if not self.is_authenticated():
            self.send_json(401, {"error": "Unauthorized"})
            return False
        return True

    def safe_join(self, base: str, rel_path: str):
        clean = unquote(rel_path).lstrip("/")
        target = os.path.abspath(os.path.join(base, clean))
        if not target.startswith(os.path.abspath(base) + os.sep) and target != os.path.abspath(base):
            return None
        return target

    # ---------------- GET ----------------
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/":
            return self.send_file(os.path.join(TEMPLATES_DIR, "index.html"), "text/html")

        if path == "/admin" or path == "/admin/":
            return self.send_file(os.path.join(TEMPLATES_DIR, "admin.html"), "text/html")

        if path.startswith("/place/"):
            return self.send_file(os.path.join(TEMPLATES_DIR, "place.html"), "text/html")

        if path.startswith("/static/"):
            rel = path[len("/static/"):]
            target = self.safe_join(STATIC_DIR, rel)
            if not target:
                return self.send_error(403, "Forbidden")
            return self.send_file(target)

        if path.startswith("/uploads/"):
            rel = path[len("/uploads/"):]
            target = self.safe_join(UPLOADS_DIR, rel)
            if not target:
                return self.send_error(403, "Forbidden")
            return self.send_file(target)

        if path == "/api/server-info":
            lan_ip = get_lan_ip()
            return self.send_json(
                200,
                {
                    "lan_ip": lan_ip,
                    "port": PORT,
                    "suggested_base_url": f"http://{lan_ip}:{PORT}",
                },
            )

        if path == "/api/admin/me":
            return self.send_json(200, {"authenticated": self.is_authenticated()})

        if path == "/api/places":
            qs = parse_qs(parsed.query)
            q = qs.get("q", [""])[0]
            places = db.list_places(q)
            return self.send_json(200, {"places": places})

        if path.startswith("/api/places/"):
            slug = unquote(path[len("/api/places/"):]).strip("/")
            place = db.get_place_by_slug(slug)
            if not place:
                return self.send_json(404, {"error": "Place not found"})
            return self.send_json(200, {"place": place})

        self.send_error(404, "Not found")

    # ---------------- POST ----------------
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/admin/login":
            try:
                data = self.read_json()
            except Exception:
                return self.send_json(400, {"error": "Invalid JSON"})
            password = str(data.get("password", ""))
            if secrets.compare_digest(password, ADMIN_PASSWORD):
                token = secrets.token_urlsafe(32)
                SESSIONS.add(token)
                return self.send_json(
                    200,
                    {"ok": True},
                    extra_headers=[
                        ("Set-Cookie", f"qr_admin_session={token}; Path=/; HttpOnly; SameSite=Lax")
                    ],
                )
            return self.send_json(401, {"error": "Invalid password"})

        if path == "/api/admin/logout":
            cookie_header = self.headers.get("Cookie", "")
            if cookie_header:
                cookie = SimpleCookie()
                cookie.load(cookie_header)
                morsel = cookie.get("qr_admin_session")
                if morsel and morsel.value in SESSIONS:
                    SESSIONS.discard(morsel.value)
            return self.send_json(
                200,
                {"ok": True},
                extra_headers=[("Set-Cookie", "qr_admin_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")],
            )

        if path == "/api/admin/places":
            if not self.require_auth():
                return
            try:
                data = self.read_json()
            except Exception:
                return self.send_json(400, {"error": "Invalid JSON"})
            if not data.get("name_th") and not data.get("name_en"):
                return self.send_json(400, {"error": "Place name is required"})
            place = db.create_place(data)
            return self.send_json(201, {"place": place})

        if path.startswith("/api/admin/places/") and path.endswith("/images"):
            if not self.require_auth():
                return
            parts = path.strip("/").split("/")
            # api / admin / places / <id> / images
            if len(parts) != 5 or not parts[3].isdigit():
                return self.send_json(400, {"error": "Invalid place ID"})
            place_id = int(parts[3])
            place = db.get_place_by_id(place_id)
            if not place:
                return self.send_json(404, {"error": "Place not found"})

            content_type = self.headers.get("Content-Type", "")
            if "multipart/form-data" in content_type:
                return self.handle_image_upload(place_id, content_type)
            elif "application/json" in content_type:
                try:
                    data = self.read_json()
                except Exception:
                    return self.send_json(400, {"error": "Invalid JSON"})
                url = str(data.get("image_url", "")).strip()
                if not url:
                    return self.send_json(400, {"error": "image_url is required"})
                img = db.add_place_image(
                    place_id,
                    url,
                    str(data.get("caption_th", "")),
                    str(data.get("caption_en", "")),
                )
                return self.send_json(201, {"image": img})
            else:
                return self.send_json(400, {"error": "Unsupported Content-Type"})

        self.send_error(404, "Not found")

    def handle_image_upload(self, place_id: int, content_type: str):
        try:
            body = self.read_body()
        except ValueError as e:
            return self.send_json(413, {"error": str(e)})

        raw_msg = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8") + body
        msg = BytesParser(policy=email_policy).parsebytes(raw_msg)
        if not msg.is_multipart():
            return self.send_json(400, {"error": "Expected multipart form data"})

        caption_th = ""
        caption_en = ""
        saved_images = []
        pending_files = []

        for part in msg.iter_parts():
            name = part.get_param("name", header="content-disposition")
            filename = part.get_filename()
            payload = part.get_payload(decode=True)
            if name == "caption_th" and payload is not None:
                caption_th = payload.decode("utf-8", errors="replace")
            elif name == "caption_en" and payload is not None:
                caption_en = payload.decode("utf-8", errors="replace")
            elif filename and payload is not None:
                ext = os.path.splitext(filename)[1].lower()
                if ext not in ALLOWED_IMAGE_EXTS:
                    return self.send_json(400, {"error": f"Unsupported image type: {ext}"})
                pending_files.append((ext, payload))

        if not pending_files:
            return self.send_json(400, {"error": "No image file provided"})

        for ext, payload in pending_files:
            new_name = f"{uuid.uuid4().hex}{ext}"
            if supabase_client.is_enabled():
                mime_type, _ = mimetypes.guess_type(new_name)
                public_url = supabase_client.storage_upload(
                    f"places/{place_id}/{new_name}",
                    payload,
                    mime_type or "application/octet-stream",
                )
                img = db.add_place_image(place_id, public_url, caption_th, caption_en)
            else:
                dest = os.path.join(UPLOADS_DIR, new_name)
                with open(dest, "wb") as f:
                    f.write(payload)
                img = db.add_place_image(place_id, f"/uploads/{new_name}", caption_th, caption_en)
            saved_images.append(img)

        return self.send_json(201, {"images": saved_images})

    # ---------------- PUT ----------------
    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/admin/places/"):
            if not self.require_auth():
                return
            place_id_str = path[len("/api/admin/places/"):].strip("/")
            if not place_id_str.isdigit():
                return self.send_json(400, {"error": "Invalid place ID"})
            try:
                data = self.read_json()
            except Exception:
                return self.send_json(400, {"error": "Invalid JSON"})
            updated = db.update_place(int(place_id_str), data)
            if not updated:
                return self.send_json(404, {"error": "Place not found"})
            return self.send_json(200, {"place": updated})

        self.send_error(404, "Not found")

    # ---------------- DELETE ----------------
    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/admin/places/"):
            if not self.require_auth():
                return
            place_id_str = path[len("/api/admin/places/"):].strip("/")
            if not place_id_str.isdigit():
                return self.send_json(400, {"error": "Invalid place ID"})
            ok = db.delete_place(int(place_id_str))
            if not ok:
                return self.send_json(404, {"error": "Place not found"})
            return self.send_json(200, {"ok": True})

        if path.startswith("/api/admin/images/"):
            if not self.require_auth():
                return
            img_id_str = path[len("/api/admin/images/"):].strip("/")
            if not img_id_str.isdigit():
                return self.send_json(400, {"error": "Invalid image ID"})
            ok = db.delete_place_image(int(img_id_str))
            if not ok:
                return self.send_json(404, {"error": "Image not found"})
            return self.send_json(200, {"ok": True})

        self.send_error(404, "Not found")


def main():
    db.init_db()
    lan_ip = get_lan_ip()
    storage_mode = "Supabase Postgres + Storage" if supabase_client.is_enabled() else "Local SQLite + uploads/"
    server = ThreadingHTTPServer((HOST, PORT), TouristQRHandler)
    print("=" * 60)
    print("  Tourist QR Code System is running!")
    print(f"  Storage    : {storage_mode}")
    print(f"  Local URL  : http://localhost:{PORT}")
    print(f"  LAN URL    : http://{lan_ip}:{PORT}  (for phone QR scan test)")
    print(f"  Admin URL  : http://localhost:{PORT}/admin")
    print(f"  Admin Pass : {ADMIN_PASSWORD}")
    print("=" * 60)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    main()
