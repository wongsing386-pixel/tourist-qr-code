import os
import re
import sqlite3
import urllib.parse
from datetime import datetime, timezone

import supabase_client

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
DB_PATH = os.path.join(DATA_DIR, "places.db")

SAMPLE_PLACES = [
    {
        "slug": "pu-kaeng-waterfall",
        "name_th": "อุทยานแห่งชาติน้ำตกปูแกง",
        "name_en": "Pu Kaeng Waterfall (Doi Luang National Park)",
        "category_th": "ธรรมชาติและน้ำตก",
        "category_en": "Nature & Waterfall",
        "summary_th": "น้ำตกหินปูน 9 ชั้นอันร่มรื่นในเขตอุทยานแห่งชาติดอยหลวง อำเภอพาน จังหวัดเชียงราย พร้อมถ้ำหินปูนและลานกางเต็นท์",
        "summary_en": "A scenic 9-tier limestone waterfall inside Doi Luang National Park, Phan District, Chiang Rai, featuring nature trails, limestone caves, and camping grounds.",
        "description_th": (
            "น้ำตกปูแกง (หน่วยพิทักษ์อุทยานแห่งชาติดอยหลวงที่ ดล.1) เป็นน้ำตกหินปูนขนาดกลางที่มีความงดงามตามธรรมชาติ "
            "มีทั้งหมด 9 ชั้น แต่ละชั้นห่างกันประมาณ 100 เมตร น้ำใสสะอาดและไม่ลึกมาก นักท่องเที่ยวสามารถลงเล่นน้ำและเดินศึกษาธรรมชาติได้\n\n"
            "ภายในบริเวณยังมีถ้ำหินปูนขนาดเล็ก-กลางให้เข้าชม รวมถึงเส้นทางเดินป่า ลานกางเต็นท์ และสิ่งอำนวยความสะดวกของอุทยานฯ "
            "เหมาะสำหรับการมาพักผ่อนแบบครอบครัวและผู้ที่รักธรรมชาติ"
        ),
        "description_en": (
            "Pu Kaeng Waterfall (Doi Luang National Park Ranger Station DL.1) is a picturesque limestone waterfall "
            "featuring 9 distinct tiers spaced roughly 100 meters apart. Its clear, shallow pools make it popular for swimming "
            "and relaxing amidst lush forest.\n\n"
            "Visitors can also explore nearby limestone caves, walk shaded nature trails, or camp at the park's designated "
            "camping area with basic visitor facilities."
        ),
        "address_th": "ตำบลแม่เย็น อำเภอพาน จังหวัดเชียงราย 57280",
        "address_en": "Mae Yen Subdistrict, Phan District, Chiang Rai 57280, Thailand",
        "hours_th": "เปิดทุกวัน 08:00 – 16:30 น.",
        "hours_en": "Daily 08:00 AM – 04:30 PM",
        "fee_th": "คนไทย ผู้ใหญ่ 20 บาท / เด็ก 10 บาท | ต่างชาติ ผู้ใหญ่ 100 บาท / เด็ก 50 บาท",
        "fee_en": "Thai: Adult 20 THB / Child 10 THB | Foreigner: Adult 100 THB / Child 50 THB",
        "latitude": 19.4422,
        "longitude": 99.6964,
        "images": [
            {
                "image_url": "/static/samples/pu-kaeng-1.svg",
                "caption_th": "สายน้ำตกหินปูน 9 ชั้น ท่ามกลางป่าเขียวขจี",
                "caption_en": "9-tier limestone waterfall surrounded by lush forest",
            },
            {
                "image_url": "/static/samples/pu-kaeng-2.svg",
                "caption_th": "เส้นทางศึกษาธรรมชาติและจุดพักผ่อน",
                "caption_en": "Nature trail and visitor rest area",
            },
        ],
    },
    {
        "slug": "chi-kong-shrine",
        "name_th": "ศาลเจ้าจี้กง (หน่ำพิ้งฮง)",
        "name_en": "Chi Kong Shrine (Nam Phing Hong)",
        "category_th": "วัดและศาลเจ้า",
        "category_en": "Temple & Shrine",
        "summary_th": "ศาลเจ้าสถาปัตยกรรมจีนโบราณท่ามกลางขุนเขา โดดเด่นด้วยเสาสีแดงและองค์พระอรหันต์จี้กงหล่อทองสำริดสูง 8.8 เมตร",
        "summary_en": "A serene Chinese-style shrine nestled among mountains, featuring iconic red pillars and an 8.8-meter bronze statue of Master Ji Gong.",
        "description_th": (
            "ศาลเจ้าจี้กง หน่ำพิ้งฮง (คุณธรรมสถานหน่ำพิ้งจียิ้งเกาะ) ตั้งอยู่ท่ามกลางหุบเขาและธรรมชาติอันเงียบสงบในอำเภอพาน จังหวัดเชียงราย "
            "โดดเด่นด้วยสถาปัตยกรรมจีนโบราณ ซุ้มประตูและเสาสีแดงขนาดใหญ่ตลอดทางเดินขึ้นสู่ตัวศาล\n\n"
            "จุดเด่นสำคัญคือองค์พระอรหันต์จี้กงองค์ใหญ่ที่หล่อด้วยทองสำริด สูง 8.8 เมตร ประดิษฐานอยู่ด้านบน "
            "พร้อมวิวทิวทัศน์ภูเขาโดยรอบที่สวยงาม เหมาะแก่การมาสักการะขอพรและถ่ายภาพ"
        ),
        "description_en": (
            "Chi Kong Shrine (Nam Phing Hong) is a tranquil Chinese-architecture shrine set amidst the mountains of "
            "Phan District, Chiang Rai. Visitors are welcomed by grand red pillars and traditional ornate gates leading up the hillside.\n\n"
            "At the upper terrace stands an impressive 8.8-meter bronze statue of Arahant Ji Gong overlooking the surrounding "
            "mountain valley, making it a peaceful destination for worship and sightseeing."
        ),
        "address_th": "หมู่ 15 บ้านวังชมภู ตำบลม่วงคำ อำเภอพาน จังหวัดเชียงราย 57120",
        "address_en": "Moo 15, Ban Wang Chomphu, Muang Kham Subdistrict, Phan District, Chiang Rai 57120",
        "hours_th": "เปิดทุกวัน 08:30 – 16:30 น.",
        "hours_en": "Daily 08:30 AM – 04:30 PM",
        "fee_th": "เข้าชมฟรี (ร่วมทำบุญตามศรัทธา)",
        "fee_en": "Free admission (donations welcome)",
        "latitude": 19.4862,
        "longitude": 99.7285,
        "images": [
            {
                "image_url": "/static/samples/chi-kong-1.svg",
                "caption_th": "ศาลเจ้าสถาปัตยกรรมจีนและองค์พระอรหันต์จี้กง",
                "caption_en": "Traditional Chinese shrine architecture and Ji Gong statue",
            },
            {
                "image_url": "/static/samples/chi-kong-2.svg",
                "caption_th": "เสาสีแดงและทิวทัศน์ขุนเขารอบศาลเจ้า",
                "caption_en": "Red pillars and mountain scenery around the shrine",
            },
        ],
    },
]


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(UPLOADS_DIR, exist_ok=True)


def get_connection():
    ensure_dirs()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def sanitize_slug(raw_slug: str, fallback_text: str = "") -> str:
    candidate = (raw_slug or "").strip().lower()
    if not candidate and fallback_text:
        candidate = fallback_text.strip().lower()
    candidate = re.sub(r"[^a-z0-9\-]+", "-", candidate)
    candidate = re.sub(r"-{2,}", "-", candidate).strip("-")
    if not candidate:
        candidate = f"place-{int(datetime.now().timestamp())}"
    return candidate


def _build_place_fields(payload: dict, existing: dict = None) -> dict:
    existing = existing or {}
    return {
        "name_th": payload.get("name_th", existing.get("name_th", "")).strip(),
        "name_en": payload.get("name_en", existing.get("name_en", "")).strip(),
        "category_th": payload.get("category_th", existing.get("category_th", "แหล่งท่องเที่ยว")).strip() or "แหล่งท่องเที่ยว",
        "category_en": payload.get("category_en", existing.get("category_en", "Attraction")).strip() or "Attraction",
        "summary_th": payload.get("summary_th", existing.get("summary_th", "")).strip(),
        "summary_en": payload.get("summary_en", existing.get("summary_en", "")).strip(),
        "description_th": payload.get("description_th", existing.get("description_th", "")).strip(),
        "description_en": payload.get("description_en", existing.get("description_en", "")).strip(),
        "address_th": payload.get("address_th", existing.get("address_th", "")).strip(),
        "address_en": payload.get("address_en", existing.get("address_en", "")).strip(),
        "hours_th": payload.get("hours_th", existing.get("hours_th", "")).strip(),
        "hours_en": payload.get("hours_en", existing.get("hours_en", "")).strip(),
        "fee_th": payload.get("fee_th", existing.get("fee_th", "")).strip(),
        "fee_en": payload.get("fee_en", existing.get("fee_en", "")).strip(),
        "latitude": float(payload.get("latitude", existing.get("latitude", 19.4422))),
        "longitude": float(payload.get("longitude", existing.get("longitude", 99.6964))),
    }


def init_db():
    if supabase_client.is_enabled():
        _seed_supabase_if_empty()
        return

    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS places (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                name_th TEXT NOT NULL,
                name_en TEXT NOT NULL,
                category_th TEXT NOT NULL DEFAULT 'แหล่งท่องเที่ยว',
                category_en TEXT NOT NULL DEFAULT 'Attraction',
                summary_th TEXT NOT NULL DEFAULT '',
                summary_en TEXT NOT NULL DEFAULT '',
                description_th TEXT NOT NULL DEFAULT '',
                description_en TEXT NOT NULL DEFAULT '',
                address_th TEXT NOT NULL DEFAULT '',
                address_en TEXT NOT NULL DEFAULT '',
                hours_th TEXT NOT NULL DEFAULT '',
                hours_en TEXT NOT NULL DEFAULT '',
                fee_th TEXT NOT NULL DEFAULT '',
                fee_en TEXT NOT NULL DEFAULT '',
                latitude REAL NOT NULL DEFAULT 19.4422,
                longitude REAL NOT NULL DEFAULT 99.6964,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS place_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                place_id INTEGER NOT NULL,
                image_url TEXT NOT NULL,
                caption_th TEXT NOT NULL DEFAULT '',
                caption_en TEXT NOT NULL DEFAULT '',
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (place_id) REFERENCES places(id) ON DELETE CASCADE
            );
            """
        )
        conn.commit()
        _seed_sqlite_if_empty(conn)
    finally:
        conn.close()


def _seed_sqlite_if_empty(conn):
    existing = conn.execute("SELECT COUNT(*) AS cnt FROM places").fetchone()["cnt"]
    if existing > 0:
        return
    now = datetime.now(timezone.utc).isoformat()
    for item in SAMPLE_PLACES:
        cur = conn.execute(
            """
            INSERT INTO places (
                slug, name_th, name_en, category_th, category_en,
                summary_th, summary_en, description_th, description_en,
                address_th, address_en, hours_th, hours_en, fee_th, fee_en,
                latitude, longitude, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["slug"], item["name_th"], item["name_en"], item["category_th"], item["category_en"],
                item["summary_th"], item["summary_en"], item["description_th"], item["description_en"],
                item["address_th"], item["address_en"], item["hours_th"], item["hours_en"], item["fee_th"], item["fee_en"],
                item["latitude"], item["longitude"], now, now,
            ),
        )
        place_id = cur.lastrowid
        for idx, img in enumerate(item["images"]):
            conn.execute(
                """
                INSERT INTO place_images (place_id, image_url, caption_th, caption_en, sort_order, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (place_id, img["image_url"], img["caption_th"], img["caption_en"], idx, now),
            )
    conn.commit()


def _seed_supabase_if_empty():
    try:
        rows = supabase_client.rest_get("places", "select=id&limit=1")
        if rows:
            return
        now = datetime.now(timezone.utc).isoformat()
        for item in SAMPLE_PLACES:
            fields = {k: v for k, v in item.items() if k != "images"}
            fields["created_at"] = now
            fields["updated_at"] = now
            created = supabase_client.rest_insert("places", fields)
            for idx, img in enumerate(item["images"]):
                supabase_client.rest_insert(
                    "place_images",
                    {
                        "place_id": created["id"],
                        "image_url": img["image_url"],
                        "caption_th": img["caption_th"],
                        "caption_en": img["caption_en"],
                        "sort_order": idx,
                        "created_at": now,
                    },
                )
    except Exception as e:
        print(f"[WARN] Supabase seed skipped: {e}")


def list_places(search: str = ""):
    if supabase_client.is_enabled():
        places = supabase_client.rest_get("places", "select=*&order=id.desc")
        if search:
            q = search.strip().lower()
            places = [
                p for p in places
                if any(
                    q in str(p.get(k, "")).lower()
                    for k in ("name_th", "name_en", "category_th", "category_en", "summary_th", "summary_en")
                )
            ]
        all_imgs = supabase_client.rest_get("place_images", "select=*&order=sort_order.asc,id.asc")
        imgs_by_place = {}
        for img in all_imgs:
            imgs_by_place.setdefault(img["place_id"], []).append(img)
        for p in places:
            p["images"] = imgs_by_place.get(p["id"], [])
        return places

    conn = get_connection()
    try:
        if search:
            q = f"%{search.strip()}%"
            rows = conn.execute(
                """
                SELECT * FROM places
                WHERE name_th LIKE ? OR name_en LIKE ? OR category_th LIKE ? OR category_en LIKE ?
                   OR summary_th LIKE ? OR summary_en LIKE ?
                ORDER BY id DESC
                """,
                (q, q, q, q, q, q),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM places ORDER BY id DESC").fetchall()

        result = []
        for row in rows:
            imgs = conn.execute(
                "SELECT * FROM place_images WHERE place_id = ? ORDER BY sort_order ASC, id ASC",
                (row["id"],),
            ).fetchall()
            data = dict(row)
            data["images"] = [dict(img) for img in imgs]
            result.append(data)
        return result
    finally:
        conn.close()


def get_place_by_slug(slug: str):
    if supabase_client.is_enabled():
        encoded = urllib.parse.quote(slug, safe="")
        rows = supabase_client.rest_get("places", f"select=*&slug=eq.{encoded}&limit=1")
        if not rows:
            return None
        place = rows[0]
        place["images"] = supabase_client.rest_get(
            "place_images", f"select=*&place_id=eq.{place['id']}&order=sort_order.asc,id.asc"
        )
        return place

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM places WHERE slug = ?", (slug,)).fetchone()
        if not row:
            return None
        imgs = conn.execute(
            "SELECT * FROM place_images WHERE place_id = ? ORDER BY sort_order ASC, id ASC",
            (row["id"],),
        ).fetchall()
        data = dict(row)
        data["images"] = [dict(img) for img in imgs]
        return data
    finally:
        conn.close()


def get_place_by_id(place_id: int):
    if supabase_client.is_enabled():
        rows = supabase_client.rest_get("places", f"select=*&id=eq.{int(place_id)}&limit=1")
        if not rows:
            return None
        place = rows[0]
        place["images"] = supabase_client.rest_get(
            "place_images", f"select=*&place_id=eq.{place['id']}&order=sort_order.asc,id.asc"
        )
        return place

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM places WHERE id = ?", (place_id,)).fetchone()
        if not row:
            return None
        imgs = conn.execute(
            "SELECT * FROM place_images WHERE place_id = ? ORDER BY sort_order ASC, id ASC",
            (row["id"],),
        ).fetchall()
        data = dict(row)
        data["images"] = [dict(img) for img in imgs]
        return data
    finally:
        conn.close()


def create_place(payload: dict):
    now = datetime.now(timezone.utc).isoformat()
    base_slug = sanitize_slug(payload.get("slug", ""), payload.get("name_en", ""))

    if supabase_client.is_enabled():
        slug = base_slug
        counter = 2
        while supabase_client.rest_get("places", f"select=id&slug=eq.{urllib.parse.quote(slug, safe='')}&limit=1"):
            slug = f"{base_slug}-{counter}"
            counter += 1
        fields = _build_place_fields(payload)
        fields.update({"slug": slug, "created_at": now, "updated_at": now})
        created = supabase_client.rest_insert("places", fields)
        created["images"] = []
        return created

    conn = get_connection()
    try:
        slug = base_slug
        counter = 2
        while conn.execute("SELECT 1 FROM places WHERE slug = ?", (slug,)).fetchone():
            slug = f"{base_slug}-{counter}"
            counter += 1
        f = _build_place_fields(payload)
        cur = conn.execute(
            """
            INSERT INTO places (
                slug, name_th, name_en, category_th, category_en,
                summary_th, summary_en, description_th, description_en,
                address_th, address_en, hours_th, hours_en, fee_th, fee_en,
                latitude, longitude, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                slug, f["name_th"], f["name_en"], f["category_th"], f["category_en"],
                f["summary_th"], f["summary_en"], f["description_th"], f["description_en"],
                f["address_th"], f["address_en"], f["hours_th"], f["hours_en"], f["fee_th"], f["fee_en"],
                f["latitude"], f["longitude"], now, now,
            ),
        )
        conn.commit()
        place_id = cur.lastrowid
    finally:
        conn.close()
    return get_place_by_id(place_id)


def update_place(place_id: int, payload: dict):
    now = datetime.now(timezone.utc).isoformat()

    if supabase_client.is_enabled():
        existing = get_place_by_id(place_id)
        if not existing:
            return None
        requested_slug = payload.get("slug")
        if requested_slug is not None and requested_slug.strip():
            new_slug = sanitize_slug(requested_slug, payload.get("name_en", existing["name_en"]))
            if new_slug != existing["slug"]:
                conflict = supabase_client.rest_get(
                    "places",
                    f"select=id&slug=eq.{urllib.parse.quote(new_slug, safe='')}&id=neq.{int(place_id)}&limit=1",
                )
                if conflict:
                    new_slug = f"{new_slug}-{place_id}"
        else:
            new_slug = existing["slug"]

        fields = _build_place_fields(payload, existing)
        fields.update({"slug": new_slug, "updated_at": now})
        updated = supabase_client.rest_update("places", f"id=eq.{int(place_id)}", fields)
        if not updated:
            return None
        updated["images"] = existing.get("images", [])
        return updated

    conn = get_connection()
    try:
        existing_row = conn.execute("SELECT * FROM places WHERE id = ?", (place_id,)).fetchone()
        if not existing_row:
            return None
        existing = dict(existing_row)
        requested_slug = payload.get("slug")
        if requested_slug is not None and requested_slug.strip():
            new_slug = sanitize_slug(requested_slug, payload.get("name_en", existing["name_en"]))
            if new_slug != existing["slug"]:
                conflict = conn.execute(
                    "SELECT 1 FROM places WHERE slug = ? AND id != ?",
                    (new_slug, place_id),
                ).fetchone()
                if conflict:
                    new_slug = f"{new_slug}-{place_id}"
        else:
            new_slug = existing["slug"]

        f = _build_place_fields(payload, existing)
        conn.execute(
            """
            UPDATE places SET
                slug = ?, name_th = ?, name_en = ?, category_th = ?, category_en = ?,
                summary_th = ?, summary_en = ?, description_th = ?, description_en = ?,
                address_th = ?, address_en = ?, hours_th = ?, hours_en = ?, fee_th = ?, fee_en = ?,
                latitude = ?, longitude = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                new_slug, f["name_th"], f["name_en"], f["category_th"], f["category_en"],
                f["summary_th"], f["summary_en"], f["description_th"], f["description_en"],
                f["address_th"], f["address_en"], f["hours_th"], f["hours_en"], f["fee_th"], f["fee_en"],
                f["latitude"], f["longitude"], now, place_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()
    return get_place_by_id(place_id)


def delete_place(place_id: int) -> bool:
    if supabase_client.is_enabled():
        existing = get_place_by_id(place_id)
        if not existing:
            return False
        for img in existing.get("images", []):
            supabase_client.storage_delete_by_public_url(img["image_url"])
        deleted = supabase_client.rest_delete("places", f"id=eq.{int(place_id)}")
        return len(deleted) > 0

    conn = get_connection()
    try:
        imgs = conn.execute("SELECT image_url FROM place_images WHERE place_id = ?", (place_id,)).fetchall()
        cur = conn.execute("DELETE FROM places WHERE id = ?", (place_id,))
        conn.commit()
        deleted = cur.rowcount > 0
    finally:
        conn.close()

    if deleted:
        for img in imgs:
            url = img["image_url"]
            if url.startswith("/uploads/"):
                fpath = os.path.join(UPLOADS_DIR, os.path.basename(url))
                if os.path.isfile(fpath):
                    try:
                        os.remove(fpath)
                    except OSError:
                        pass
    return deleted


def add_place_image(place_id: int, image_url: str, caption_th: str = "", caption_en: str = ""):
    now = datetime.now(timezone.utc).isoformat()

    if supabase_client.is_enabled():
        existing_imgs = supabase_client.rest_get(
            "place_images", f"select=sort_order&place_id=eq.{int(place_id)}&order=sort_order.desc&limit=1"
        )
        next_order = (existing_imgs[0]["sort_order"] + 1) if existing_imgs else 0
        return supabase_client.rest_insert(
            "place_images",
            {
                "place_id": int(place_id),
                "image_url": image_url,
                "caption_th": caption_th.strip(),
                "caption_en": caption_en.strip(),
                "sort_order": next_order,
                "created_at": now,
            },
        )

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 AS next_order FROM place_images WHERE place_id = ?",
            (place_id,),
        ).fetchone()
        next_order = row["next_order"] if row else 0
        cur = conn.execute(
            """
            INSERT INTO place_images (place_id, image_url, caption_th, caption_en, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (place_id, image_url, caption_th.strip(), caption_en.strip(), next_order, now),
        )
        conn.commit()
        img_id = cur.lastrowid
        img = conn.execute("SELECT * FROM place_images WHERE id = ?", (img_id,)).fetchone()
        return dict(img) if img else None
    finally:
        conn.close()


def delete_place_image(image_id: int) -> bool:
    if supabase_client.is_enabled():
        rows = supabase_client.rest_get("place_images", f"select=*&id=eq.{int(image_id)}&limit=1")
        if not rows:
            return False
        supabase_client.storage_delete_by_public_url(rows[0]["image_url"])
        deleted = supabase_client.rest_delete("place_images", f"id=eq.{int(image_id)}")
        return len(deleted) > 0

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM place_images WHERE id = ?", (image_id,)).fetchone()
        if not row:
            return False
        conn.execute("DELETE FROM place_images WHERE id = ?", (image_id,))
        conn.commit()
        image_url = row["image_url"]
    finally:
        conn.close()

    if image_url.startswith("/uploads/"):
        fpath = os.path.join(UPLOADS_DIR, os.path.basename(image_url))
        if os.path.isfile(fpath):
            try:
                os.remove(fpath)
            except OSError:
                pass
    return True
