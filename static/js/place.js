(function () {
  let currentPlace = null;
  let mapInstance = null;
  let activeImageIdx = 0;

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getSlugFromPath() {
    const parts = window.location.pathname.split("/").filter(Boolean);
    return parts.length >= 2 ? decodeURIComponent(parts[1]) : "";
  }

  function openLightbox(src, alt) {
    const lb = document.getElementById("lightbox");
    const img = document.getElementById("lightboxImg");
    if (!lb || !img) return;
    img.src = src;
    img.alt = alt || "";
    lb.classList.add("open");
  }

  function renderPlace() {
    const container = document.getElementById("placeContainer");
    if (!container) return;

    if (!currentPlace) {
      container.innerHTML = `<div class="panel empty-state">${escapeHtml(I18N.t("notFound"))}</div>`;
      return;
    }

    const p = currentPlace;
    const name = I18N.field(p, "name");
    const category = I18N.field(p, "category");
    const summary = I18N.field(p, "summary");
    const description = I18N.field(p, "description");
    const address = I18N.field(p, "address");
    const hours = I18N.field(p, "hours");
    const fee = I18N.field(p, "fee");
    const images = p.images && p.images.length ? p.images : [{ image_url: "/static/samples/pu-kaeng-1.svg", caption_th: name, caption_en: name }];
    if (activeImageIdx >= images.length) activeImageIdx = 0;
    const mainImg = images[activeImageIdx];
    const gmapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(p.latitude + "," + p.longitude)}`;

    document.title = `${name} | ${I18N.t("brandTitle")}`;

    container.innerHTML = `
      <article class="detail-card">
        <div class="gallery-hero">
          <img id="mainGalleryImg" class="gallery-main-img" src="${escapeHtml(mainImg.image_url)}" alt="${escapeHtml(name)}" />
          ${
            images.length > 1
              ? `<div class="gallery-thumbs">
                  ${images
                    .map(
                      (img, idx) => `
                    <img class="gallery-thumb ${idx === activeImageIdx ? "active" : ""}" data-idx="${idx}" src="${escapeHtml(img.image_url)}" alt="${escapeHtml(I18N.field(img, "caption") || name)}" />
                  `
                    )
                    .join("")}
                </div>`
              : ""
          }
        </div>

        <div class="detail-body">
          <span class="badge">${escapeHtml(category)}</span>
          <h1 class="detail-title">${escapeHtml(name)}</h1>
          ${summary ? `<p class="detail-summary">${escapeHtml(summary)}</p>` : ""}

          <div class="info-grid">
            ${
              hours
                ? `<div class="info-box">
                    <div class="info-box-label">${escapeHtml(I18N.t("hoursLabel"))}</div>
                    <div class="info-box-value">${escapeHtml(hours)}</div>
                  </div>`
                : ""
            }
            ${
              fee
                ? `<div class="info-box">
                    <div class="info-box-label">${escapeHtml(I18N.t("feeLabel"))}</div>
                    <div class="info-box-value">${escapeHtml(fee)}</div>
                  </div>`
                : ""
            }
            ${
              address
                ? `<div class="info-box">
                    <div class="info-box-label">${escapeHtml(I18N.t("addressLabel"))}</div>
                    <div class="info-box-value">${escapeHtml(address)}</div>
                  </div>`
                : ""
            }
            <div class="info-box">
              <div class="info-box-label">${escapeHtml(I18N.t("coordsLabel"))}</div>
              <div class="info-box-value">${Number(p.latitude).toFixed(5)}, ${Number(p.longitude).toFixed(5)}</div>
            </div>
          </div>

          ${
            description
              ? `<h2 class="section-heading">${escapeHtml(I18N.t("aboutHeading"))}</h2>
                 <div class="detail-description">${escapeHtml(description)}</div>`
              : ""
          }

          <h2 class="section-heading">${escapeHtml(I18N.t("mapHeading"))}</h2>
          <div id="placeMap" class="map-box"></div>
          <div class="map-actions">
            <a href="${escapeHtml(gmapsUrl)}" target="_blank" rel="noopener" class="btn btn-primary">
              ${escapeHtml(I18N.t("openGoogleMaps"))}
            </a>
            <button id="copyLinkBtn" type="button" class="btn btn-outline">
              ${escapeHtml(I18N.t("copyLink"))}
            </button>
          </div>
        </div>
      </article>
    `;

    // Gallery interactions
    const mainEl = document.getElementById("mainGalleryImg");
    if (mainEl) {
      mainEl.addEventListener("click", () => openLightbox(mainImg.image_url, name));
    }
    container.querySelectorAll(".gallery-thumb").forEach((el) => {
      el.addEventListener("click", () => {
        activeImageIdx = Number(el.dataset.idx);
        renderPlace();
      });
    });

    // Copy link
    const copyBtn = document.getElementById("copyLinkBtn");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(window.location.href);
          I18N.showToast(I18N.t("linkCopied"));
        } catch {
          I18N.showToast(window.location.href);
        }
      });
    }

    // Leaflet map
    if (mapInstance) {
      mapInstance.remove();
      mapInstance = null;
    }
    const mapEl = document.getElementById("placeMap");
    if (mapEl && window.L) {
      mapInstance = L.map(mapEl).setView([p.latitude, p.longitude], 14);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
        maxZoom: 19,
      }).addTo(mapInstance);
      L.marker([p.latitude, p.longitude]).addTo(mapInstance).bindPopup(`<strong>${escapeHtml(name)}</strong>`).openPopup();
    }
  }

  async function loadPlace() {
    const container = document.getElementById("placeContainer");
    const slug = getSlugFromPath();
    if (!slug) {
      renderPlace();
      return;
    }
    if (container) {
      container.innerHTML = `<div class="panel empty-state">${I18N.lang === "en" ? "Loading attraction info..." : "กำลังโหลดข้อมูลสถานที่และแผนที่..."}</div>`;
    }
    try {
      const res = await fetch(`/api/places/${encodeURIComponent(slug)}`);
      if (res.ok) {
        const data = await res.json();
        currentPlace = data.place;
      } else {
        currentPlace = null;
      }
    } catch {
      currentPlace = null;
    }
    renderPlace();
  }

  document.addEventListener("DOMContentLoaded", () => {
    const lb = document.getElementById("lightbox");
    const lbClose = document.getElementById("lightboxClose");
    if (lb && lbClose) {
      lbClose.addEventListener("click", () => lb.classList.remove("open"));
      lb.addEventListener("click", (e) => {
        if (e.target === lb) lb.classList.remove("open");
      });
    }
    loadPlace();
    I18N.onChange(renderPlace);
  });
})();
