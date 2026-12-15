(() => {
  // 필드명이 API와 다르면 key만 수정
  const CONFIG = {
    gear: {
      title: "장비 수정",
      url: (id) => `/gear/${id}`,
      fields: [
        { key: "name", label: "이름", type: "text", required: true },
        { key: "category", label: "카테고리", type: "text", required: true },
        {
          key: "weight_g",
          label: "무게(g)",
          type: "number",
          min: 0,
          step: 1,
          required: true,
        },
        {
          key: "quantity",
          label: "수량",
          type: "number",
          min: 1,
          step: 1,
          required: true,
        },
      ],
    },
    trip: {
      title: "여행 수정",
      url: (id) => `/trips/${id}`,
      fields: [
        { key: "name", label: "여행 이름", type: "text", required: true },
        { key: "start_date", label: "시작일", type: "date", required: true },
        { key: "end_date", label: "종료일", type: "date", required: true },
        { key: "course", label: "코스", type: "textarea" },
        { key: "water_source", label: "수원", type: "text" },
      ],
    },
  };

  async function save(kind, item, values) {
    const cfg = CONFIG[kind];
    // 화면에 없는 필드(알 수 없는 필드)는 기존 값을 그대로 유지
    const body = { ...item, ...values };
    delete body.id;
    const res = await fetch(cfg.url(item.id), {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) {
      let detail = "";
      try {
        const data = await res.json();
        detail = Array.isArray(data.detail)
          ? data.detail
              .map((d) => (d.loc || []).slice(-1)[0])
              .filter(Boolean)
              .join(", ") + " 값을 확인하세요."
          : data.detail;
      } catch {}
      throw new Error(detail || `수정 실패(${res.status})`);
    }
  }

  /** 수정 버튼을 만들어 돌려준다. 카드/슬롯에 append 하면 된다. */
  window.makeEditButton = function (kind, item) {
    const cfg = CONFIG[kind];
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "edit-btn";
    btn.textContent = "✎";
    btn.title = cfg.title;
    btn.setAttribute("aria-label", cfg.title);
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      window.openEditDialog({
        title: cfg.title,
        fields: cfg.fields,
        values: item,
        onSubmit: async (values) => {
          await save(kind, item, values);
          location.reload();
        },
      });
    });
    return btn;
  };
})();
