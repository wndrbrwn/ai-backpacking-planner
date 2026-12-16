// API 응답 필드명이 다르면 여기만 수정
const FIELD = {
  id: "id",
  name: "name",
  start: "start_date",
  end: "end_date",
  course: "course",
  water: "water_sources",
};

// pack-summary 키 -> 표시 라벨 (없는 키는 키 이름 그대로 표시)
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

let trips = [];
let selectedId = null;

const $ = (id) => document.getElementById(id);

function calcDays(t) {
  const s = t[FIELD.start],
    e = t[FIELD.end];
  if (!s || !e) return null;
  const diff = (new Date(e) - new Date(s)) / 86400000;
  return Number.isNaN(diff) ? null : diff + 1;
}

function fmtValue(key, v) {
  if (typeof v !== "number") return escapeHtml(v);
  if (key.endsWith("_g"))
    return v >= 1000 ? `${(v / 1000).toFixed(2)} kg` : `${v} g`;
  if (key.endsWith("_kcal") || key === "food_kcal")
    return `${v.toLocaleString()} kcal`;
  if (key.endsWith("_liters") || key.endsWith("_l")) return `${v} L`;
  return v.toLocaleString();
}

function splitCourse(text) {
  return String(text || "")
    .split(/\n|→|->|>/)
    .map((s) => s.trim())
    .filter(Boolean);
}

/* ---------- List ---------- */
async function load() {
  trips = await api("/trips");
  renderList();
  if (selectedId && trips.some((t) => t[FIELD.id] === selectedId)) {
    selectTrip(selectedId);
  } else if (trips.length) {
    selectTrip(trips[0][FIELD.id]);
  } else {
    selectedId = null;
    $(
      "detail"
    ).innerHTML = `<div class="empty">여행을 먼저 등록해 보세요.</div>`;
  }
}

function renderList() {
  if (!trips.length) {
    $(
      "trip-list"
    ).innerHTML = `<div class="empty">등록된 여행이 없습니다.</div>`;
    return;
  }
  $("trip-list").innerHTML = trips
    .map((t) => {
      const d = calcDays(t);
      return `
        <div class="trip-item ${
          t[FIELD.id] === selectedId ? "selected" : ""
        }" data-id="${t[FIELD.id]}">
          <div class="trip-item__name">${escapeHtml(t[FIELD.name])}</div>
          <div class="trip-item__meta">${escapeHtml(
            t[FIELD.start] || ""
          )} ~ ${escapeHtml(t[FIELD.end] || "")}${d ? ` · ${d}일` : ""}</div>
        </div>`;
    })
    .join("");
  $("trip-list")
    .querySelectorAll(".trip-item")
    .forEach((el) => {
      el.onclick = () => selectTrip(Number(el.dataset.id));
    });
}

/* ---------- Detail ---------- */
async function selectTrip(id) {
  selectedId = id;
  renderList();
  const t = trips.find((x) => x[FIELD.id] === id);
  if (!t) return;

  const steps = splitCourse(t[FIELD.course]);
  const timeline = steps.length
    ? `<ol class="timeline">${steps
        .map((s, i) => {
          const tag = i === 0 ? "START" : i === steps.length - 1 ? "GOAL" : "";
          return `<li>${
            tag ? `<span class="timeline__tag">${tag}</span>` : ""
          }${escapeHtml(s)}</li>`;
        })
        .join("")}</ol>`
    : `<div class="card__sub">코스가 입력되지 않았습니다.</div>`;

  const days = calcDays(t);

  $("detail").innerHTML = `
      <div class="card">
        <div class="detail__head">
          <div>
            <div class="detail__title">${escapeHtml(t[FIELD.name])}</div>
            <div class="card__sub">${escapeHtml(
              t[FIELD.start] || ""
            )} ~ ${escapeHtml(t[FIELD.end] || "")}${
    days ? ` · ${days}일` : ""
  }</div>
          </div>
          <div class="detail__actions">
            <a class="btn" href="quest.html?trip=${id}">QUEST</a>
            <button class="btn btn--danger" id="del-trip">DELETE</button>
          </div>
        </div>
      </div>
  
      <div class="card">
        <div class="card__label">Route</div>
        ${timeline}
        ${
          t[FIELD.water]
            ? `<div class="card__sub" style="margin-top:10px">💧 수원: ${escapeHtml(
                t[FIELD.water]
              )}</div>`
            : ""
        }
      </div>
  
      <div class="card">
        <div class="card__label">Pack Summary</div>
        <div id="summary"><div class="card__sub">계산 중...</div></div>
      </div>`;

  $("del-trip").onclick = () => removeTrip(id);
  $("del-trip").parentElement.prepend(makeEditButton("trip", t));
  loadSummary(id);
}

async function loadSummary(id) {
  const box = $("summary");
  try {
    const data = await api(`/trips/${id}/pack-summary`);
    if (selectedId !== id) return;
    box.innerHTML = renderSummary(data);
  } catch (e) {
    box.innerHTML = `<div class="card__sub">요약을 불러오지 못했습니다: ${escapeHtml(
      e.message
    )}</div>`;
  }
}

function renderSummary(data) {
  const cards = [];
  const subs = [];

  for (const [key, val] of Object.entries(data)) {
    if (val === null || typeof val !== "object") {
      cards.push(`
          <div class="card">
            <div class="card__label">${escapeHtml(LABELS[key] || key)}</div>
            <div class="card__value">${fmtValue(key, val)}</div>
          </div>`);
    } else {
      const rows = Array.isArray(val)
        ? val.map((v) => (typeof v === "object" ? JSON.stringify(v) : v))
        : Object.entries(val).map(
            ([k, v]) =>
              `${LABELS[k] || k}: ${
                typeof v === "object" ? JSON.stringify(v) : fmtValue(k, v)
              }`
          );
      subs.push(`
          <div class="summary-sub">
            <div class="summary-sub__title">${escapeHtml(
              LABELS[key] || key
            )}</div>
            <ul>${rows.map((r) => `<li>${escapeHtml(r)}</li>`).join("")}</ul>
          </div>`);
    }
  }
  return `<div class="summary-grid">${cards.join("")}</div>${subs.join("")}`;
}

/* ---------- Create / Delete ---------- */
async function removeTrip(id) {
  if (!confirm("이 여행을 삭제할까요? 체크리스트도 함께 삭제됩니다.")) return;
  try {
    await api(`/trips/${id}`, { method: "DELETE" });
    if (selectedId === id) selectedId = null;
    await load();
  } catch (e) {
    alert(`삭제 실패: ${e.message}`);
  }
}

$("trip-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("form-error").textContent = "";
  const body = {
    [FIELD.name]: $("t-name").value.trim(),
    [FIELD.start]: $("t-start").value,
    [FIELD.end]: $("t-end").value,
    [FIELD.course]: $("t-course").value.trim(),
    [FIELD.water]: $("t-water").value.trim(),
  };
  if (body[FIELD.end] < body[FIELD.start]) {
    $("form-error").textContent = "도착일이 출발일보다 빠릅니다.";
    return;
  }
  try {
    const created = await api("/trips", { method: "POST", body });
    e.target.reset();
    if (created && created[FIELD.id]) selectedId = created[FIELD.id];
    await load();
  } catch (err) {
    $("form-error").textContent = `등록 실패: ${err.message}`;
  }
});

load().catch((e) => {
  $("trip-list").innerHTML = `<div class="empty">불러오기 실패: ${escapeHtml(
    e.message
  )}</div>`;
});
