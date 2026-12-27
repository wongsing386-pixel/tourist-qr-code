(function () {
  let cachedPlaces = [];

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderPlaces() {
    const grid = document.getElementById("placesGrid");
    if (!grid) return;

    if (!cachedPlaces.length) {
      grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">${escapeHtml(I18N.t("noPlaces"))}</div>`;
      return;
    }

    grid.innerHTML = cachedPlaces
      .map((p) => {
        const name = I18N.field(p, "name");
        const category = I18N.field(p, "category");
        const summary = I18N.field(p, "summary");
        const thumb = p.images && p.images.length ? p.images[0].image_url : "/static/samples/pu-kaeng-1.svg";
        return `
          <a href="/place/${encodeURIComponent(p.slug)}" class="place-card">
            <img class="place-card-img" src="${escapeHtml(thumb)}" alt="${escapeHtml(name)}" loading="lazy" />
            <div class="place-card-body">
              <div><span class="badge">${escapeHtml(category)}</span></div>
              <h3>${escapeHtml(name)}</h3>
              <p>${escapeHtml(summary)}</p>
              <div class="place-card-footer">
                <span>${escapeHtml(I18N.t("viewDetails"))}</span>
              </div>
            </div>
          </a>
        `;
      })
      .join("");
  }

  async function fetchPlaces(query = "") {
    const url = query ? `/api/places?q=${encodeURIComponent(query)}` : "/api/places";
    const res = await fetch(url);
    const data = await res.json();
    cachedPlaces = data.places || [];
    renderPlaces();
  }

  document.addEventListener("DOMContentLoaded", () => {
    fetchPlaces();
    const form = document.getElementById("searchForm");
    const input = document.getElementById("searchInput");
    if (form) {
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        fetchPlaces(input ? input.value.trim() : "");
      });
    }
    I18N.onChange(renderPlaces);
  });
})();
