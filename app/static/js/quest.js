const STORE_KEY = "trailpack.trip";
const $ = (id) => document.getElementById(id);

let trips = [];
let tripId = null;
let items = [];

async function init() {
  trips = await api("/trips");
  if (!trips.length) {
    $("no-trip").hidden = false;
    $("trip-select").parentElement.hidden = true;
    return;
  }
  $("trip-select").innerHTML = trips
    .map((t) => `<option value="${t.id}">${escapeHtml(t.name)}</option>`)
    .join("");

  const fromUrl = Number(new URLSearchParams(location.search).get("trip"));
  const saved = Number(localStorage.getItem(STORE_KEY));
  const candidates = [fromUrl, saved];
  const found = candidates.find((id) => trips.some((t) => t.id === id));
  tripId = found || trips[0].id;

  $("trip-select").value = tripId;
  $("trip-select").onchange = () => {
    tripId = Number($("trip-select").value);
    localStorage.setItem(STORE_KEY, tripId);
    loadChecklist();
  };
  localStorage.setItem(STORE_KEY, tripId);

  $("quest-app").hidden = false;
  $("gen-btn").onclick = generate;
  await loadChecklist();
}

async function loadChecklist() {
  $("gen-msg").textContent = "";
  $("gen-msg").classList.remove("err");
  try {
    const data = await api(`/trips/${tripId}/checklist`);
    items = data.items || [];
    render();
  } catch (e) {
    $("quest-list").innerHTML = `<div class="empty">불러오기 실패: ${escapeHtml(
      e.message
    )}</div>`;
  }
}

function render() {
  renderXp();

  if (!items.length) {
    $(
      "quest-list"
    ).innerHTML = `<div class="empty">아직 퀘스트가 없습니다. GENERATE QUESTS를 눌러 AI 체크리스트를 만들어 보세요.</div>`;
    return;
  }

  const groups = new Map();
  items.forEach((it) => {
    const cat = it.category || "etc";
    if (!groups.has(cat)) groups.set(cat, []);
    groups.get(cat).push(it);
  });

  $("quest-list").innerHTML = [...groups.entries()]
    .map(
      ([cat, list]) => `
      <div class="q-group">
        <div class="q-group__title">${escapeHtml(cat)} (${
        list.filter((i) => i.checked).length
      }/${list.length})</div>
        ${list.map(itemHtml).join("")}
      </div>`
    )
    .join("");

  $("quest-list")
    .querySelectorAll(".q-item")
    .forEach((el) => {
      el.onclick = () => toggle(Number(el.dataset.id));
    });
}

function itemHtml(it) {
  const done = Boolean(it.checked);
  return `
    <div class="q-item ${done ? "done" : ""}" data-id="${it.id}">
      <div class="q-box">${done ? "✓" : ""}</div>
      <div>
        <div class="q-item__name">${escapeHtml(it.name)}</div>
        ${
          it.reason
            ? `<div class="q-item__reason">${escapeHtml(it.reason)}</div>`
            : ""
        }
      </div>
    </div>`;
}

function renderXp() {
  const total = items.length;
  const done = items.filter((i) => Boolean(i.checked)).length;
  const pct = total ? Math.round((done / total) * 100) : 0;
  $("xp-text").textContent = `${pct}%`;
  $("xp-sub").textContent = total ? `${done} / ${total} quests` : "퀘스트 없음";
  $("xp-fill").style.width = `${pct}%`;
  $("xp-clear").hidden = !(total > 0 && done === total);
}

async function toggle(id) {
  const it = items.find((i) => i.id === id);
  if (!it) return;
  const next = !Boolean(it.checked);
  it.checked = next; // optimistic update
  render();
  try {
    await api(`/checklist/items/${id}`, {
      method: "PATCH",
      body: { checked: next },
    });
  } catch (e) {
    it.checked = !next; // rollback
    render();
    alert(`저장 실패: ${e.message}`);
  }
}

async function generate() {
  if (
    items.length &&
    !confirm("기존 체크리스트가 새 결과로 교체됩니다. 계속할까요?")
  )
    return;
  const btn = $("gen-btn");
  const msg = $("gen-msg");
  btn.disabled = true;
  btn.textContent = "GENERATING...";
  msg.classList.remove("err");
  msg.textContent =
    "AI가 준비물을 정리하는 중입니다. 모델 상태에 따라 몇 분까지 걸릴 수 있어요.";
  try {
    await api(`/ai/trips/${tripId}/checklist`, { method: "POST" });
    await loadChecklist();
    msg.textContent = "퀘스트가 생성되었습니다.";
  } catch (e) {
    msg.classList.add("err");
    msg.textContent = `생성 실패: ${e.message} (무료 모델은 일시적으로 실패할 수 있으니 잠시 후 다시 시도해 주세요)`;
  } finally {
    btn.disabled = false;
    btn.textContent = "GENERATE QUESTS";
  }
}

init().catch((e) => {
  $("no-trip").hidden = false;
  $("no-trip").textContent = `불러오기 실패: ${e.message}`;
});
