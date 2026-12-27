(function () {
  let places = [];
  let selectedPlace = null;
  let adminMap = null;
  let adminMarker = null;
  let suggestedBaseUrl = window.location.origin;

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  const FIELD_IDS = [
    "name_th",
    "name_en",
    "slug",
    "category_th",
    "category_en",
    "summary_th",
    "summary_en",
    "description_th",
    "description_en",
    "address_th",
    "address_en",
    "hours_th",
    "hours_en",
    "fee_th",
    "fee_en",
    "latitude",
    "longitude",
  ];

  function initAdminMap(lat, lng) {
    const mapEl = document.getElementById("adminMap");
    if (!mapEl || !window.L) return;
    if (!adminMap) {
      adminMap = L.map(mapEl).setView([lat, lng], 13);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
        maxZoom: 19,
      }).addTo(adminMap);
      adminMarker = L.marker([lat, lng], { draggable: true }).addTo(adminMap);

      adminMap.on("click", (e) => {
        updateCoords(e.latlng.lat, e.latlng.lng);
      });
      adminMarker.on("dragend", () => {
        const pos = adminMarker.getLatLng();
        updateCoords(pos.lat, pos.lng);
      });
    } else {
      adminMap.setView([lat, lng], 13);
      adminMarker.setLatLng([lat, lng]);
    }
    setTimeout(() => adminMap && adminMap.invalidateSize(), 120);
  }

  function updateCoords(lat, lng) {
    document.getElementById("latitude").value = Number(lat).toFixed(6);
    document.getElementById("longitude").value = Number(lng).toFixed(6);
    if (adminMarker) {
      adminMarker.setLatLng([lat, lng]);
    }
  }

  function renderPlaceList() {
    const listEl = document.getElementById("adminPlaceList");
    if (!listEl) return;
    if (!places.length) {
      listEl.innerHTML = `<div class="empty-state">${escapeHtml(I18N.t("noPlaces"))}</div>`;
      return;
    }
    listEl.innerHTML = places
      .map((p) => {
        const active = selectedPlace && selectedPlace.id === p.id ? "active" : "";
        return `
          <div class="admin-place-item ${active}" data-id="${p.id}">
            <div class="admin-place-item-title">${escapeHtml(p.name_th || p.name_en)}</div>
            <div class="admin-place-item-sub">${escapeHtml(p.name_en)} • /place/${escapeHtml(p.slug)}</div>
          </div>
        `;
      })
      .join("");

    listEl.querySelectorAll(".admin-place-item").forEach((el) => {
      el.addEventListener("click", () => {
        const id = Number(el.dataset.id);
        const found = places.find((item) => item.id === id);
        if (found) selectPlace(found);
      });
    });
  }

  function renderImages() {
    const grid = document.getElementById("adminImagesGrid");
    if (!grid || !selectedPlace) return;
    const imgs = selectedPlace.images || [];
    grid.innerHTML = imgs
      .map(
        (img) => `
        <div class="admin-img-card">
          <img src="${escapeHtml(img.image_url)}" alt="" />
          <button type="button" class="admin-img-del" data-img-id="${img.id}">×</button>
        </div>
      `
      )
      .join("");

    grid.querySelectorAll(".admin-img-del").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const imgId = Number(btn.dataset.imgId);
        const res = await fetch(`/api/admin/images/${imgId}`, { method: "DELETE" });
        if (res.ok) {
          selectedPlace.images = selectedPlace.images.filter((i) => i.id !== imgId);
          renderImages();
          I18N.showToast(I18N.t("deletedToast"));
        }
      });
    });
  }

  function selectPlace(place) {
    selectedPlace = place;
    renderPlaceList();

    const heading = document.getElementById("editorHeading");
    const previewBtn = document.getElementById("previewLinkBtn");
    const qrBtn = document.getElementById("openQrBtn");
    const delBtn = document.getElementById("deletePlaceBtn");
    const photosSec = document.getElementById("photosSection");

    if (place) {
      heading.setAttribute("data-i18n", "editTitle");
      heading.textContent = I18N.t("editTitle");
      FIELD_IDS.forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.value = place[id] ?? "";
      });
      previewBtn.href = `/place/${encodeURIComponent(place.slug)}`;
      previewBtn.style.display = "inline-flex";
      qrBtn.style.display = "inline-flex";
      delBtn.style.display = "inline-flex";
      photosSec.style.display = "block";
      renderImages();
      initAdminMap(Number(place.latitude) || 19.4422, Number(place.longitude) || 99.6964);
    } else {
      heading.setAttribute("data-i18n", "createTitle");
      heading.textContent = I18N.t("createTitle");
      document.getElementById("placeForm").reset();
      document.getElementById("latitude").value = "19.4422";
      document.getElementById("longitude").value = "99.6964";
      previewBtn.style.display = "none";
      qrBtn.style.display = "none";
      delBtn.style.display = "none";
      photosSec.style.display = "none";
      initAdminMap(19.4422, 99.6964);
    }
  }

  async function loadPlaces(selectId = null) {
    const res = await fetch("/api/places");
    const data = await res.json();
    places = data.places || [];
    renderPlaceList();
    if (selectId) {
      const found = places.find((p) => p.id === selectId);
      if (found) {
        selectPlace(found);
        return;
      }
    }
    if (places.length && !selectedPlace) {
      selectPlace(places[0]);
    } else if (!places.length) {
      selectPlace(null);
    }
  }

  function getQrTargetUrl() {
    if (!selectedPlace) return "";
    const baseInput = document.getElementById("qrBaseUrl");
    const base = (baseInput ? baseInput.value.trim() : suggestedBaseUrl).replace(/\/+$/, "");
    return `${base}/place/${encodeURIComponent(selectedPlace.slug)}`;
  }

  function renderQrPreview() {
    if (!selectedPlace || !window.qrcode) return;
    const url = getQrTargetUrl();
    document.getElementById("qrTargetUrl").textContent = url;

    const qr = qrcode(0, "M");
    qr.addData(url);
    qr.make();

    const previewBox = document.getElementById("qrPreviewBox");
    previewBox.innerHTML = qr.createSvgTag({ cellSize: 6, margin: 2 });
    const label = document.createElement("div");
    label.style.marginTop = "10px";
    label.style.fontWeight = "700";
    label.style.fontSize = "0.95rem";
    label.textContent = `${selectedPlace.name_th} / ${selectedPlace.name_en}`;
    previewBox.appendChild(label);
  }

  function downloadQrPng() {
    if (!selectedPlace || !window.qrcode) return;
    const url = getQrTargetUrl();
    const qr = qrcode(0, "M");
    qr.addData(url);
    qr.make();

    const count = qr.getModuleCount();
    const cell = 12;
    const pad = 40;
    const qrSize = count * cell;
    const width = qrSize + pad * 2;
    const height = qrSize + pad * 2 + 95;

    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, width, height);

    ctx.fillStyle = "#16241d";
    for (let r = 0; r < count; r++) {
      for (let c = 0; c < count; c++) {
        if (qr.isDark(r, c)) {
          ctx.fillRect(pad + c * cell, pad + r * cell, cell, cell);
        }
      }
    }

    ctx.fillStyle = "#0f766e";
    ctx.font = "bold 22px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(selectedPlace.name_th || "", width / 2, qrSize + pad + 40);

    ctx.fillStyle = "#54665d";
    ctx.font = "16px sans-serif";
    ctx.fillText(selectedPlace.name_en || "", width / 2, qrSize + pad + 68);

    const a = document.createElement("a");
    a.download = `qr-${selectedPlace.slug}.png`;
    a.href = canvas.toDataURL("image/png");
    a.click();
  }

  function downloadQrSvg() {
    if (!selectedPlace || !window.qrcode) return;
    const url = getQrTargetUrl();
    const qr = qrcode(0, "M");
    qr.addData(url);
    qr.make();
    const svgText = qr.createSvgTag({ cellSize: 8, margin: 4 });
    const blob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
    const a = document.createElement("a");
    a.download = `qr-${selectedPlace.slug}.svg`;
    a.href = URL.createObjectURL(blob);
    a.click();
  }

  async function checkAuthAndBoot() {
    const [meRes, infoRes] = await Promise.all([fetch("/api/admin/me"), fetch("/api/server-info")]);
    const me = await meRes.json();
    if (infoRes.ok) {
      const info = await infoRes.json();
      if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
        suggestedBaseUrl = info.suggested_base_url || window.location.origin;
      } else {
        suggestedBaseUrl = window.location.origin;
      }
    }

    const loginSec = document.getElementById("loginSection");
    const dashSec = document.getElementById("dashboardSection");
    const logoutBtn = document.getElementById("logoutBtn");

    if (me.authenticated) {
      loginSec.style.display = "none";
      dashSec.style.display = "grid";
      logoutBtn.style.display = "inline-flex";
      await loadPlaces();
    } else {
      loginSec.style.display = "block";
      dashSec.style.display = "none";
      logoutBtn.style.display = "none";
    }
  }

  async function compressImageFile(file) {
    if (!file.type.startsWith("image/") || file.type === "image/svg+xml" || file.type === "image/gif") {
      return file;
    }
    const img = await new Promise((resolve, reject) => {
      const el = new Image();
      const url = URL.createObjectURL(file);
      el.onload = () => {
        URL.revokeObjectURL(url);
        resolve(el);
      };
      el.onerror = (err) => {
        URL.revokeObjectURL(url);
        reject(err);
      };
      el.src = url;
    });

    const maxDim = 1600;
    let { width, height } = img;
    if (width > maxDim || height > maxDim) {
      if (width >= height) {
        height = Math.round((height * maxDim) / width);
        width = maxDim;
      } else {
        width = Math.round((width * maxDim) / height);
        height = maxDim;
      }
    }

    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(img, 0, 0, width, height);

    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/webp", 0.82));
    if (!blob || blob.size >= file.size) {
      return file;
    }
    const baseName = file.name.replace(/\.[^.]+$/, "");
    return new File([blob], `${baseName}.webp`, { type: "image/webp" });
  }

  document.addEventListener("DOMContentLoaded", () => {
    checkAuthAndBoot();

    document.getElementById("loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const pw = document.getElementById("loginPassword").value;
      const errEl = document.getElementById("loginError");
      errEl.style.display = "none";
      const res = await fetch("/api/admin/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: pw }),
      });
      if (res.ok) {
        await checkAuthAndBoot();
      } else {
        errEl.textContent = "รหัสผ่านไม่ถูกต้อง / Invalid password";
        errEl.style.display = "block";
      }
    });

    document.getElementById("logoutBtn").addEventListener("click", async () => {
      await fetch("/api/admin/logout", { method: "POST" });
      selectedPlace = null;
      await checkAuthAndBoot();
    });

    document.getElementById("addNewBtn").addEventListener("click", () => {
      selectPlace(null);
    });

    document.getElementById("placeForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {};
      FIELD_IDS.forEach((id) => {
        payload[id] = document.getElementById(id).value;
      });
      const isEdit = Boolean(selectedPlace);
      const url = isEdit ? `/api/admin/places/${selectedPlace.id}` : "/api/admin/places";
      const method = isEdit ? "PUT" : "POST";

      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (res.ok) {
        const data = await res.json();
        I18N.showToast(I18N.t("savedToast"));
        await loadPlaces(data.place.id);
      } else {
        const err = await res.json().catch(() => ({}));
        alert(err.error || "Error saving place");
      }
    });

    document.getElementById("deletePlaceBtn").addEventListener("click", async () => {
      if (!selectedPlace) return;
      if (!confirm(I18N.t("confirmDeletePlace"))) return;
      const res = await fetch(`/api/admin/places/${selectedPlace.id}`, { method: "DELETE" });
      if (res.ok) {
        selectedPlace = null;
        I18N.showToast(I18N.t("deletedToast"));
        await loadPlaces();
      }
    });

    document.getElementById("uploadForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!selectedPlace) return;
      const input = document.getElementById("photoFiles");
      if (!input.files.length) return;
      const submitBtn = e.target.querySelector('button[type="submit"]');
      if (submitBtn) submitBtn.disabled = true;

      try {
        const fd = new FormData();
        let rawBytes = 0;
        let finalBytes = 0;
        for (const file of input.files) {
          rawBytes += file.size;
          const compressed = await compressImageFile(file);
          finalBytes += compressed.size;
          fd.append("images", compressed);
        }
        const res = await fetch(`/api/admin/places/${selectedPlace.id}/images`, {
          method: "POST",
          body: fd,
        });
        if (res.ok) {
          const data = await res.json();
          selectedPlace.images = (selectedPlace.images || []).concat(data.images || []);
          input.value = "";
          renderImages();
          const savedPct = rawBytes > 0 ? Math.max(0, Math.round((1 - finalBytes / rawBytes) * 100)) : 0;
          I18N.showToast(`${I18N.t("uploadedToast")} (-${savedPct}% / ${Math.round(finalBytes / 1024)} KB)`);
        } else {
          const err = await res.json().catch(() => ({}));
          alert(err.error || "Upload failed");
        }
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });

    // Sync manual coordinate inputs back to map marker
    ["latitude", "longitude"].forEach((id) => {
      document.getElementById(id).addEventListener("change", () => {
        const lat = parseFloat(document.getElementById("latitude").value);
        const lng = parseFloat(document.getElementById("longitude").value);
        if (!Number.isNaN(lat) && !Number.isNaN(lng) && adminMap && adminMarker) {
          adminMarker.setLatLng([lat, lng]);
          adminMap.setView([lat, lng]);
        }
      });
    });

    // QR Modal
    const qrModal = document.getElementById("qrModal");
    const qrBaseUrl = document.getElementById("qrBaseUrl");
    document.getElementById("openQrBtn").addEventListener("click", () => {
      if (!qrBaseUrl.value) qrBaseUrl.value = suggestedBaseUrl;
      renderQrPreview();
      qrModal.classList.add("open");
    });
    qrBaseUrl.addEventListener("input", renderQrPreview);
    document.getElementById("qrCloseBtn").addEventListener("click", () => qrModal.classList.remove("open"));
    qrModal.addEventListener("click", (e) => {
      if (e.target === qrModal) qrModal.classList.remove("open");
    });
    document.getElementById("downloadPngBtn").addEventListener("click", downloadQrPng);
    document.getElementById("downloadSvgBtn").addEventListener("click", downloadQrSvg);
  });
})();
