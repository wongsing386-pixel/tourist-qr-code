# ระบบนำเที่ยว QR Code (Bilingual Tourist QR Code System)

ระบบเก็บข้อมูลแหล่งท่องเที่ยวพร้อมแผนที่ รูปภาพ ข้อความ (รองรับภาษาไทย / อังกฤษ) และหน้า Admin สำหรับจัดการข้อมูลและสร้างป้าย QR Code

- **รันบนเครื่อง (Local):** ใช้ฐานข้อมูล SQLite (`data/places.db`) และเก็บรูปใน `uploads/` อัตโนมัติ
- **รันออนไลน์ (Production / Render):** เชื่อมต่อ **Supabase Postgres + Supabase Storage** เมื่อกำหนดค่า `SUPABASE_URL` และ `SUPABASE_SERVICE_ROLE_KEY` พร้อมระบบบีบอัดรูปอัตโนมัติก่อนอัปโหลด

## การใช้งานบนเครื่อง (Quick Start)

```bash
python3 server.py
```

- **หน้าแรก (สำหรับนักท่องเที่ยว):** `http://localhost:8000`
- **หน้า Admin:** `http://localhost:8000/admin` (รหัสผ่านเริ่มต้น `admin1234`)

## การตั้งค่า Supabase (ฟรีถาวร ไม่ให้ข้อมูลหายบน Render)

1. สมัครและสร้างโปรเจกต์ใหม่ที่ [supabase.com](https://supabase.com)
2. เปิด **SQL Editor** ใน Supabase แล้วคัดลอกคำสั่งจากไฟล์ [`supabase_schema.sql`](supabase_schema.sql) ไปกด **Run** (จะสร้างตาราง `places`, `place_images` และ Storage Bucket ชื่อ `place-images` ให้อัตโนมัติ)
3. ไปที่ **Project Settings → API** แล้วคัดลอกค่า:
   - `Project URL` → ใส่ในตัวแปร `SUPABASE_URL`
   - `service_role` secret key → ใส่ในตัวแปร `SUPABASE_SERVICE_ROLE_KEY`
4. นำค่าทั้ง 2 ไปใส่ใน **Environment Variables** ของ Render (แล้วกด Deploy)

## ป้องกัน Supabase หลับ (Keep-Alive ฟรีด้วย GitHub Actions)

โปรเจกต์มีไฟล์ `.github/workflows/keep-alive.yml` ที่คอยยิงเช็ก `/api/places` วันละ 2 รอบให้อัตโนมัติ:
1. เปิด Repository บน GitHub → **Settings → Secrets and variables → Actions → Variables**
2. กด **New repository variable**
3. ตั้งชื่อ `APP_URL` และใส่ URL เว็บ Render ของคุณ (เช่น `https://tourist-qr-code.onrender.com`)
