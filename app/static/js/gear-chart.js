(() => {
  const F = { category: "category", weight: "weight_g", qty: "quantity" };

  async function render() {
    const box = document.querySelector("#weight-chart");
    if (!box) return;
    let items = [];
    try {
      const res = await fetch("/gear");
      items = res.ok ? await res.json() : [];
    } catch {}
    box.replaceChildren();

    const totals = new Map();
    for (const it of items) {
      const cat = it[F.category] || "기타";
      const w = (Number(it[F.weight]) || 0) * (Number(it[F.qty]) || 1);
      totals.set(cat, (totals.get(cat) || 0) + w);
    }
    const rows = [...totals.entries()].sort((a, b) => b[1] - a[1]);
    if (!rows.length) {
      const p = document.createElement("p");
      p.textContent = "등록된 장비가 없습니다.";
      box.append(p);
      return;
    }
    const sum = rows.reduce((s, r) => s + r[1], 0);
    const max = rows[0][1] || 1;

    for (const [cat, w] of rows) {
      const row = document.createElement("div");
      row.className = "wc-row";
      const name = document.createElement("span");
      name.className = "wc-name";
      name.textContent = cat;
      const track = document.createElement("div");
      track.className = "wc-track";
      const bar = document.createElement("div");
      bar.className = "wc-bar";
      bar.style.width = `${Math.max((w / max) * 100, 2)}%`;
      track.append(bar);
      const val = document.createElement("span");
      val.className = "wc-val";
      val.textContent = `${(w / 1000).toFixed(2)}kg · ${Math.round(
        (w / sum) * 100
      )}%`;
      row.append(name, track, val);
      box.append(row);
    }
  }
  render();
})();
