const NAV_ITEMS = [
  { href: "index.html", label: "BASE" },
  { href: "trips.html", label: "TRIPS" },
  { href: "gear.html", label: "GEAR" },
  { href: "meal.html", label: "MEAL" },
  { href: "quest.html", label: "QUEST" },
];

function renderHeader() {
  const current = location.pathname.split("/").pop() || "index.html";
  const links = NAV_ITEMS.map(
    (n) =>
      `<a href="${n.href}" class="${current === n.href ? "active" : ""}">${
        n.label
      }</a>`
  ).join("");

  document.getElementById("site-header").innerHTML = `
      <div class="site-header__inner">
        <a class="logo" href="index.html">⛺ TRAIL PACK</a>
        <nav class="nav">${links}</nav>
      </div>`;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    throw new Error(detail.detail || `HTTP ${res.status}`);
  }
  return res.status === 204 ? null : res.json();
}

function escapeHtml(str) {
  return String(str ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[
        c
      ])
  );
}

document.addEventListener("DOMContentLoaded", renderHeader);
