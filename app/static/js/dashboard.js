const FIELD = { id: "id", name: "name", start: "start_date", end: "end_date" };
const STORE_KEY = "trailpack.trip";
const TARGET_G = 10000;

const LABELS = {
  total_weight_g: "총 배낭 무게",
  gear_weight_g: "장비 무게",
  food_weight_g: "식량 무게",
  water_weight_g: "물 무게",
  food_kcal: "식량 열량",
  water_liters: "물 필요량",
  water_l: "물 필요량",
  days: "일수",
  nights: "박수",
};

const $ = (id) => document.getElementById(id);
let trips = [];

function fmtValue(key, v) {
  if (typeof v !== "number") return escapeHtml(v);
  if (key === "total_kg") return `${v} kg`;
  if (key.endsWith("_g"))
    return v >= 1000 ? `${(v / 1000).toFixed(2)} kg` : `${v} g`;
  if (key.endsWith("kcal")) return `${v.toLocaleString()} kcal`;
  if (key.endsWith("_liters") || key.endsWith("_l")) return `${v} L`;
  return v.toLocaleString();
}

function fmtWeight(g) {
  return g >= 1000 ? `${(g / 1000).toFixed(2)} kg` : `${g} g`;
}

function dday(startStr) {
  if (!startStr) return "";
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const start = new Date(startStr);
  start.setHours(0, 0, 0, 0);
  const diff = Math.round((start - today) / 86400000);
  if (Number.isNaN(diff)) return "";
  if (diff > 0) return `D-${diff}`;
  if (diff === 0) return "D-DAY";
  return `D+${Math.abs(diff)}`;
}

function tripDays(t) {
  const d = (new Date(t[FIELD.end]) - new Date(t[FIELD.start])) / 86400000;
  return Number.isNaN(d) ? null : d + 1;
}

async function init() {
  trips = await api("/trips");
  if (!trips.length) {
    $("dash-empty").hidden = false;
    $("trip-select").parentElement.hidden = true;
    return;
  }
  $("trip-select").innerHTML = trips
    .map(
      (t) =>
        `<option value="${t[FIELD.id]}">${escapeHtml(t[FIELD.name])}</option>`
    )
    .join("");

  const saved = Number(localStorage.getItem(STORE_KEY));
  const initial = trips.some((t) => t[FIELD.id] === saved)
    ? saved
    : trips[0][FIELD.id];
  $("trip-select").value = initial;
  $("trip-select").onchange = () => show(Number($("trip-select").value));
  await show(initial);
}

async function show(id) {
  localStorage.setItem(STORE_KEY, id);
  const t = trips.find((x) => x[FIELD.id] === id);
  if (!t) return;

  $("dash").hidden = false;
  $("hero-name").textContent = t[FIELD.name];
  const days = tripDays(t);
  $("hero-meta").textContent = `${t[FIELD.start] || ""} ~ ${
    t[FIELD.end] || ""
  }${days ? ` · ${days}일` : ""}`;
  $("hero-dday").textContent = dday(t[FIELD.start]);
  $("quest-link").href = `quest.html?trip=${id}`;

  loadSummary(id);
  loadQuest(id);
  loadGear();
}

async function loadSummary(id) {
  const box = $("summary");
  box.innerHTML = `<div class="card__sub">계산 중...</div>`;
  try {
    const data = await api(`/trips/${id}/pack-summary`);
    if (Number($("trip-select").value) !== id) return;
    const cards = Object.entries(data)
      .filter(
        ([k, v]) => (v === null || typeof v !== "object") && k !== "total_g"
      )
      .map(
        ([k, v]) => `
        <div class="card">
          <div class="card__label">${escapeHtml(LABELS[k] || k)}</div>
          <div class="card__value">${fmtValue(k, v)}</div>
        </div>`
      );
    box.innerHTML =
      cards.join("") || `<div class="empty">요약 데이터가 없습니다.</div>`;
  } catch (e) {
    box.innerHTML = `<div class="empty">요약 불러오기 실패: ${escapeHtml(
      e.message
    )}</div>`;
  }
}

async function loadQuest(id) {
  try {
    const data = await api(`/trips/${id}/checklist`);
    const items = data.items || [];
    const done = items.filter((i) => Boolean(i.checked)).length;
    const pct = items.length ? Math.round((done / items.length) * 100) : 0;
    $("quest-text").textContent = items.length
      ? `${done} / ${items.length} (${pct}%)`
      : "퀘스트 없음";
    $("quest-fill").style.width = `${pct}%`;
  } catch (e) {
    $("quest-text").textContent = "-";
  }
}

async function loadGear() {
  try {
    const gear = await api("/gear");
    const total = gear.reduce(
      (s, g) => s + (g.weight_g || 0) * (g.quantity || 1),
      0
    );
    $("gear-text").textContent = fmtWeight(total);
    $("gear-sub").textContent = `${gear.length}개 장비 등록됨`;
  } catch (e) {
    $("gear-text").textContent = "-";
  }
}

init().catch((e) => {
  $("dash-empty").hidden = false;
  $("dash-empty").textContent = `불러오기 실패: ${e.message}`;
});
