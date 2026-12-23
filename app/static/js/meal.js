(() => {
  // 여행 필드명이 다르면 여기만 수정
  const F = { id: "id", name: "name", start: "start_date", end: "end_date" };

  const $ = (s) => document.querySelector(s);

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function daysBetween(start, end) {
    if (!start || !end) return null;
    const d = (new Date(end) - new Date(start)) / 86400000 + 1;
    return Number.isFinite(d) && d >= 1 ? Math.min(Math.round(d), 14) : null;
  }

  function setStatus(msg, isError = false) {
    const s = $("#status");
    s.textContent = msg;
    s.className = "status" + (isError ? " error" : "");
  }

  let trips = [];

  async function loadTrips() {
    try {
      const res = await fetch("/trips");
      trips = res.ok ? await res.json() : [];
    } catch {
      trips = [];
    }
    const sel = $("#trip");
    sel.replaceChildren();
    if (!trips.length) sel.append(new Option("(여행 없음 - 직접 입력)", ""));
    trips.forEach((t) => sel.append(new Option(t[F.name], t[F.id])));
    onTripChange();
  }

  async function onTripChange() {
    const t = trips.find((x) => String(x[F.id]) === $("#trip").value);

    $("#summary").replaceChildren();
    $("#menu").replaceChildren();
    $("#extra").replaceChildren();

    if (!t) {
      setStatus("여행을 선택하면 식단을 저장하고 불러올 수 있습니다.");
      return;
    }

    const d = Number(t.days) || daysBetween(t[F.start], t[F.end]);

    if (d) $("#days").value = Math.min(d, 14);
    if ($("#people")) $("#people").value = t.people || 1;

    setStatus("저장된 식단을 확인하는 중...");

    try {
      const res = await fetch(`/ai/meal-plan/${t[F.id]}`);
      const data = await res.json();

      if ($("#trip").value !== String(t[F.id])) return;

      if (res.status === 404) {
        setStatus("이 여행에 저장된 식단이 없습니다.");
        return;
      }

      if (!res.ok) {
        throw new Error(data.detail || "식단 조회 실패");
      }

      render(data);
      setStatus("저장된 식단을 불러왔습니다.");
    } catch (e) {
      setStatus(e.message, true);
    }
  }

  function stat(label, value) {
    const b = el("div", "meal-stat");
    b.append(el("span", "label", label), el("span", "value", value));
    return b;
  }

  function listBox(title, items, mapper) {
    const box = el("div", "box");
    box.append(el("h4", "", title));
    const ul = el("ul");
    items.forEach((i) => ul.append(el("li", "", mapper(i))));
    box.append(ul);
    return box;
  }

  function render({ plan, menu }) {
    const sum = $("#summary");
    // 예전에 저장된 식단에는 planned_days가 없다
    const spare = (plan.planned_days ?? plan.days) - plan.days;
    const spareNote = spare > 0 ? ` (+${spare} DAY)` : "";
    sum.replaceChildren(
      stat(`TOTAL KCAL${spareNote}`, plan.total_kcal.toLocaleString()),
      stat("FOOD / DAY", `${plan.food_g_per_person_per_day} g`),
      stat(`FOOD TOTAL${spareNote}`, `${(plan.food_g_all / 1000).toFixed(1)} kg`)
    );

    const m = $("#menu");
    m.replaceChildren();
    menu.days.forEach((d, i) => {
      const card = el("article", "meal-day");
      const h = el("h3");
      h.append(
        el("span", "", `DAY ${d.day ?? i + 1}`),
        el("span", "", d.approx_kcal ? `${d.approx_kcal} kcal` : "")
      );
      const dl = el("dl");
      [
        ["아침", d.breakfast],
        ["점심", d.lunch],
        ["저녁", d.dinner],
        ["간식", d.snacks],
      ].forEach(([k, v]) => {
        dl.append(el("dt", "", k), el("dd", "", v || "-"));
      });
      card.append(h, dl);
      m.append(card);
    });

    const ex = $("#extra");
    ex.replaceChildren();
    if (menu.shopping_list.length)
      ex.append(
        listBox(
          "SHOPPING",
          menu.shopping_list,
          (i) => `${i.name ?? ""}${i.amount ? " - " + i.amount : ""}`
        )
      );
    if (menu.tips.length)
      ex.append(listBox("TIPS", menu.tips, (t) => String(t)));
  }

  async function generate() {
    const btn = $("#generate");
    const tid = $("#trip").value;
    btn.disabled = true;
    setStatus("식단을 만드는 중입니다. 모델 상태에 따라 몇 분까지 걸릴 수 있어요.");
    const body = {
      trip_id: tid ? Number(tid) : null,
      days: Number($("#days").value),
      people: Number($("#people").value),
      daily_kcal: Number($("#kcal").value),
      style: $("#style").value.trim() || "가벼운 조리",
      avoid: $("#avoid").value.trim(),
      use_stove: $("#stove").checked,
    };
    try {
      const res = await fetch("/ai/meal-plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok)
        throw new Error(
          typeof data.detail === "string" ? data.detail : "입력값을 확인하세요."
        );
      render(data);
      if (tid) {
        setStatus("완료! 여행에 식단을 저장했습니다.");
      } else {
        setStatus("완료! 여행을 선택하지 않아 저장하지 않았습니다.");
      }
    } catch (e) {
      setStatus(e.message, true);
    } finally {
      btn.disabled = false;
    }
  }

  $("#trip").addEventListener("change", onTripChange);
  $("#generate").addEventListener("click", generate);
  loadTrips();
})();
