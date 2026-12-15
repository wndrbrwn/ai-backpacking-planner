(() => {
  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  /**
   * fields: [{ key, label, type: "text"|"number"|"date"|"textarea", min, max, step, required }]
   * values: 현재 값 객체
   * onSubmit(newValues): Promise, 실패 시 throw Error(메시지)
   */
  window.openEditDialog = function ({ title, fields, values, onSubmit }) {
    const dlg = el("dialog", "edit-dialog");
    const form = el("form");
    form.method = "dialog";
    form.append(el("h2", "edit-title", title));

    const inputs = {};
    fields.forEach((f) => {
      const label = el("label", "edit-field");
      label.append(el("span", "", f.label));
      const input = f.type === "textarea" ? el("textarea") : el("input");
      if (f.type !== "textarea") input.type = f.type || "text";
      if (f.min !== undefined) input.min = f.min;
      if (f.max !== undefined) input.max = f.max;
      if (f.step !== undefined) input.step = f.step;
      if (f.required) input.required = true;
      input.value = values[f.key] ?? "";
      inputs[f.key] = { input, type: f.type };
      label.append(input);
      form.append(label);
    });

    const msg = el("p", "edit-error");
    msg.setAttribute("role", "alert");
    const actions = el("div", "edit-actions");
    const cancel = el("button", "pixel-btn secondary", "취소");
    cancel.type = "button";
    const save = el("button", "pixel-btn", "저장");
    save.type = "submit";
    actions.append(cancel, save);
    form.append(msg, actions);
    dlg.append(form);
    document.body.append(dlg);

    cancel.addEventListener("click", () => dlg.close());
    dlg.addEventListener("close", () => dlg.remove());

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const out = {};
      for (const [key, { input, type }] of Object.entries(inputs)) {
        out[key] = type === "number" ? Number(input.value) : input.value.trim();
      }
      save.disabled = true;
      msg.textContent = "";
      try {
        await onSubmit(out);
        dlg.close();
      } catch (err) {
        msg.textContent = err.message || "저장에 실패했습니다.";
        save.disabled = false;
      }
    });

    dlg.showModal();
    Object.values(inputs)[0]?.input.focus();
  };
})();
