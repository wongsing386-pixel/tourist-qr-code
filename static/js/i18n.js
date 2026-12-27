(function () {
  const DICT = {
    th: {
      brandTitle: "ระบบนำเที่ยว QR Code",
      adminBtn: "จัดการระบบ (Admin)",
      homeBtn: "หน้าแรก",
      heroTitle: "สำรวจแหล่งท่องเที่ยวด้วย QR Code",
      heroSubtitle: "สแกน QR Code เพื่อดูประวัติ ภาพถ่าย เวลาเปิด-ปิด และแผนที่นำทางของแต่ละสถานที่",
      searchPlaceholder: "ค้นหาสถานที่ท่องเที่ยว...",
      searchBtn: "ค้นหา",
      viewDetails: "ดูรายละเอียดและแผนที่ →",
      noPlaces: "ไม่พบข้อมูลสถานที่ท่องเที่ยว",
      backHome: "← กลับหน้ารวมสถานที่",
      hoursLabel: "เวลาเปิด-ปิด",
      feeLabel: "ค่าเข้าชม",
      addressLabel: "ที่อยู่",
      coordsLabel: "พิกัด GPS",
      aboutHeading: "รายละเอียดและประวัติสถานที่",
      mapHeading: "แผนที่และการเดินทาง",
      openGoogleMaps: "นำทางด้วย Google Maps",
      copyLink: "คัดลอกลิงก์",
      linkCopied: "คัดลอกลิงก์แล้ว!",
      notFound: "ไม่พบสถานที่ที่ต้องการ",
      adminTitle: "ระบบจัดการแหล่งท่องเที่ยวและ QR Code",
      loginTitle: "เข้าสู่ระบบผู้ดูแล (Admin)",
      loginHint: "กรอกรหัสผ่านผู้ดูแลระบบเพื่อเพิ่ม แก้ไข และสร้าง QR Code",
      passwordLabel: "รหัสผ่าน",
      loginBtn: "เข้าสู่ระบบ",
      logoutBtn: "ออกจากระบบ",
      placesList: "รายการสถานที่",
      addNewBtn: "+ เพิ่มสถานที่ใหม่",
      createTitle: "เพิ่มสถานที่ใหม่",
      editTitle: "แก้ไขข้อมูลสถานที่",
      saveBtn: "บันทึกข้อมูล",
      deleteBtn: "ลบสถานที่",
      qrBtn: "สร้าง QR Code",
      previewBtn: "ดูหน้าจริง",
      mapPickerHint: "คลิกบนแผนที่เพื่อปักหมุดพิกัดอัตโนมัติ",
      photosHeading: "รูปภาพสถานที่",
      uploadBtn: "อัปโหลดรูปภาพ",
      qrModalTitle: "QR Code สำหรับพิมพ์ป้าย",
      qrBaseUrlLabel: "โดเมน/URL หลัก (ใช้ IP เครื่องเพื่อสแกนทดสอบด้วยมือถือได้)",
      downloadPng: "ดาวน์โหลด PNG (พร้อมชื่อป้าย)",
      downloadSvg: "ดาวน์โหลด SVG",
      closeBtn: "ปิด",
      savedToast: "บันทึกข้อมูลเรียบร้อยแล้ว",
      deletedToast: "ลบข้อมูลเรียบร้อยแล้ว",
      uploadedToast: "อัปโหลดรูปภาพแล้ว",
      confirmDeletePlace: "ต้องการลบสถานที่นี้ใช่หรือไม่?",
    },
    en: {
      brandTitle: "QR Tourist Guide",
      adminBtn: "Admin Panel",
      homeBtn: "Home",
      heroTitle: "Explore Attractions via QR Code",
      heroSubtitle: "Scan a QR Code to view history, photos, opening hours, and interactive navigation maps.",
      searchPlaceholder: "Search attractions...",
      searchBtn: "Search",
      viewDetails: "View details & map →",
      noPlaces: "No attractions found",
      backHome: "← Back to all attractions",
      hoursLabel: "Opening Hours",
      feeLabel: "Admission Fee",
      addressLabel: "Address",
      coordsLabel: "GPS Coordinates",
      aboutHeading: "About This Place",
      mapHeading: "Map & Directions",
      openGoogleMaps: "Navigate with Google Maps",
      copyLink: "Copy Link",
      linkCopied: "Link copied!",
      notFound: "Attraction not found",
      adminTitle: "Attraction & QR Code Manager",
      loginTitle: "Admin Login",
      loginHint: "Enter the admin password to manage places and generate QR codes.",
      passwordLabel: "Password",
      loginBtn: "Sign In",
      logoutBtn: "Sign Out",
      placesList: "Attractions",
      addNewBtn: "+ Add New Place",
      createTitle: "Add New Attraction",
      editTitle: "Edit Attraction",
      saveBtn: "Save Changes",
      deleteBtn: "Delete Place",
      qrBtn: "Generate QR Code",
      previewBtn: "View Public Page",
      mapPickerHint: "Click anywhere on the map to set GPS coordinates",
      photosHeading: "Place Photos",
      uploadBtn: "Upload Photos",
      qrModalTitle: "Printable QR Code",
      qrBaseUrlLabel: "Base URL (use your LAN IP to scan & test with your phone)",
      downloadPng: "Download PNG (Labeled Card)",
      downloadSvg: "Download SVG",
      closeBtn: "Close",
      savedToast: "Saved successfully",
      deletedToast: "Deleted successfully",
      uploadedToast: "Photo uploaded",
      confirmDeletePlace: "Are you sure you want to delete this place?",
    },
  };

  function getInitialLang() {
    const params = new URLSearchParams(window.location.search);
    const qLang = params.get("lang");
    if (qLang === "th" || qLang === "en") {
      localStorage.setItem("qr_lang", qLang);
      return qLang;
    }
    const saved = localStorage.getItem("qr_lang");
    return saved === "en" ? "en" : "th";
  }

  let currentLang = getInitialLang();
  const listeners = [];

  function t(key) {
    return (DICT[currentLang] && DICT[currentLang][key]) || DICT.th[key] || key;
  }

  function applyTranslations() {
    document.documentElement.lang = currentLang;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      el.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      el.setAttribute("placeholder", t(key));
    });
    document.querySelectorAll(".lang-toggle button").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.lang === currentLang);
    });
  }

  function setLang(lang) {
    if (lang !== "th" && lang !== "en") return;
    currentLang = lang;
    localStorage.setItem("qr_lang", lang);
    applyTranslations();
    listeners.forEach((fn) => fn(lang));
  }

  function onChange(fn) {
    listeners.push(fn);
  }

  function field(obj, base) {
    const primary = obj[`${base}_${currentLang}`];
    const fallback = obj[`${base}_${currentLang === "th" ? "en" : "th"}`];
    return primary || fallback || "";
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(el._timer);
    el._timer = setTimeout(() => el.classList.remove("show"), 2600);
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".lang-toggle button").forEach((btn) => {
      btn.addEventListener("click", () => setLang(btn.dataset.lang));
    });
    applyTranslations();
  });

  window.I18N = {
    get lang() {
      return currentLang;
    },
    t,
    setLang,
    onChange,
    field,
    applyTranslations,
    showToast,
  };
})();
