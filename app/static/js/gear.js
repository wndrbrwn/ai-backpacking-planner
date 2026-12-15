// API 응답 필드명이 다르면 여기만 수정
const FIELD = {
  id: "id",
  name: "name",
  category: "category",
  weight: "weight_g",
  qty: "quantity",
  total: "total_weight_g", // /gear/summary
};

const TARGET_G = 10000;
const ICONS = {
  shelter: "⛺",
  sleep: "🛌",
  cook: "🍳",
  clothes: "🧥",
  water: "💧",
  safety: "🧭",
  etc: "🎒",
};

let items = [];
let activeCat = "all";

const $ = (id) => document.getElementById(id);

function fmtWeight(g) {
  return g >= 1000 ? `${(g / 1000).toFixed(2)} kg` : `${g} g`;
}

async function load() {
  items = await api("/gear");
  renderFilter();
  renderInventory();
  await renderSummary();
}

async function renderSummary() {
  let total;
  try {
    const s = await api("/gear/summary");
    total = s[FIELD.total];
  } catch (e) {
    total = undefined;
  }
  if (total === undefined) {
    total = items.reduce(
      (sum, it) => sum + (it[FIELD.weight] || 0) * (it[FIELD.qty] || 1),
      0
    );
  }
  $("total-weight").textContent = fmtWeight(total);
  $("item-count").textContent = `${items.length} items`;
  const pct = Math.min((total / TARGET_G) * 100, 100);
  const fill = $("meter-fill");
  fill.style.width = `${pct}%`;
  fill.classList.toggle("over", total > TARGET_G);
}

function renderFilter() {
  const cats = ["all", ...new Set(items.map((i) => i[FIELD.category]))];
  $("filter").innerHTML = cats
    .map(
      (c) =>
        `<button data-cat="${escapeHtml(c)}" class="${
          c === activeCat ? "active" : ""
        }">${escapeHtml(c)}</button>`
    )
    .join("");
  $("filter")
    .querySelectorAll("button")
    .forEach((b) => {
      b.onclick = () => {
        activeCat = b.dataset.cat;
        renderFilter();
        renderInventory();
      };
    });
}

function renderInventory() {
  const list = items.filter(
    (i) => activeCat === "all" || i[FIELD.category] === activeCat
  );
  if (list.length === 0) {
    $(
      "inventory"
    ).innerHTML = `<div class="empty">장비가 없습니다. 위에서 추가해 보세요.</div>`;
    return;
  }
  $("inventory").innerHTML = list
    .map((i) => {
      const cat = i[FIELD.category];
      const qty = i[FIELD.qty] || 1;
      return `
        <div class="slot" data-id="${i[FIELD.id]}">
          ${qty > 1 ? `<span class="slot__qty">x${qty}</span>` : ""}
          <div class="slot__icon">${ICONS[cat] || ICONS.etc}</div>
          <div class="slot__name">${escapeHtml(i[FIELD.name])}</div>
          <div class="slot__cat">${escapeHtml(cat)}</div>
          <div class="slot__weight">${fmtWeight(i[FIELD.weight] || 0)}</div>
          <button class="slot__del" data-id="${i[FIELD.id]}">DROP</button>
        </div>`;
    })
    .join("");

  $("inventory")
    .querySelectorAll(".slot__del")
    .forEach((b) => {
      b.onclick = () => removeItem(b.dataset.id);
    });

  $("inventory")
    .querySelectorAll(".slot")
    .forEach((slot) => {
      const item = list.find((i) => String(i[FIELD.id]) === slot.dataset.id);

      if (item) {
        slot.append(makeEditButton("gear", item));
      }
    });
}

async function removeItem(id) {
  if (!confirm("이 장비를 삭제할까요?")) return;
  try {
    await api(`/gear/${id}`, { method: "DELETE" });
    await load();
  } catch (e) {
    alert(`삭제 실패: ${e.message}`);
  }
}

$("gear-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("form-error").textContent = "";
  const body = {
    [FIELD.name]: $("f-name").value.trim(),
    [FIELD.category]: $("f-category").value,
    [FIELD.weight]: Number($("f-weight").value),
    [FIELD.qty]: Number($("f-qty").value),
  };
  try {
    await api("/gear", { method: "POST", body });
    e.target.reset();
    $("f-qty").value = 1;
    await load();
  } catch (err) {
    $("form-error").textContent = `추가 실패: ${err.message}`;
  }
});

load().catch((e) => {
  $("inventory").innerHTML = `<div class="empty">불러오기 실패: ${escapeHtml(
    e.message
  )}</div>`;
});
