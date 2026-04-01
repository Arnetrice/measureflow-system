/**
 * Change Orders UI + API integration.
 *
 * Spec alignment:
 * - COs live on the measure sheet page (embedded section + modal form).
 * - Lifecycle: Draft -> Submitted (email + seal handled by backend).
 * - Email recipient + idempotency are handled backend-side.
 */

(function () {
  /** Set true when create/submit CO is supported end-to-end. */
  const CHANGE_ORDERS_ACTIONS_ENABLED = false;
  window.CHANGE_ORDERS_ACTIONS_ENABLED = CHANGE_ORDERS_ACTIONS_ENABLED;

  const PHASE_OPTIONS = [
    "During Final Measure",
    "During Installation",
    "Other",
  ];

  // Field change options for Change Orders UI.
  const FIELD_OPTIONS = [
    { field_name: "stucco", label: "Stucco" },
    { field_name: "bucking", label: "Bucking" },
    { field_name: "trim", label: "Trim" },
    { field_name: "coil_wrap", label: "Coil Wrap" },
    { field_name: "sill_replacement", label: "Sill Replacement" },
    { field_name: "floor_cut_back", label: "Floor Cut Back" },
    { field_name: "build_out", label: "Build Out" },
    { field_name: "other", label: "Other" },
  ];

  let currentCoId = null; // Used for retries (email failures keep CO in Draft).

  function getMeasureSheetIdFromDOM() {
    const el = document.getElementById("measureSheetId");
    if (!el) return null;

    // Initial page uses an input; final page uses a readonly div.
    const raw = (el.tagName && el.tagName.toLowerCase() === "input") ? el.value : (el.textContent || "");
    const v = (raw || "").trim();
    if (!v) return null;
    // Final template uses '-' placeholder initially.
    if (v === "-" || v.toLowerCase() === "n/a") return null;
    return v;
  }

  function getSubmittedByFromDOM() {
    // Initial measure page has a user input "createdBy".
    const createdByEl = document.getElementById("createdBy");
    if (createdByEl && createdByEl.value && createdByEl.value.trim()) return createdByEl.value.trim();
    // Final measure page: use the current measure sheet creator if available.
    if (window.currentMeasureSheetForChangeOrders?.created_by) {
      const v = String(window.currentMeasureSheetForChangeOrders.created_by).trim();
      if (v) return v;
    }
    // Final measure page doesn't have user auth; backend defaults to Installer if missing.
    return "Installer";
  }

  function ensureStyles() {
    const existing = document.getElementById("changeOrdersStyles");
    if (existing) return;

    const style = document.createElement("style");
    style.id = "changeOrdersStyles";
    style.textContent = `
      .co-section { margin: 30px 0; padding: 20px; background: #f8f9fa; border-radius: 8px; border: 1px solid #e9ecef; }
      .co-header { display:flex; align-items:center; justify-content:space-between; gap: 12px; margin-bottom: 15px; }
      .co-header h3 { margin: 0; color: #2c3e50; font-size: 18px; font-weight: 600; display:flex; align-items:center; gap: 8px; }
      .co-badge { display:inline-flex; align-items:center; gap: 8px; padding: 8px 12px; border-radius: 999px; background:#fff; border: 1px solid #dee2e6; color:#495057; font-weight:600; font-size: 13px; }
      .co-list { display:flex; flex-direction:column; gap: 10px; }
      .co-row { background:#fff; border: 1px solid #e9ecef; border-radius: 8px; padding: 12px 14px; }
      .co-row-top { display:flex; align-items:flex-start; justify-content:space-between; gap: 12px; }
      .co-status { font-weight:700; color:#8B0000; }
      .co-phase { color:#495057; font-weight:600; }
      .co-submitted { color:#6c757d; font-size: 12px; white-space:nowrap; }
      .co-notes-preview { margin-top: 6px; color:#2c3e50; font-size: 13px; line-height: 1.35; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      .co-btn { background: #fff; border: 1px solid #dee2e6; color:#2c3e50; padding: 10px 14px; border-radius: 6px; font-weight: 700; cursor:pointer; }
      .co-btn:disabled, .co-btn[disabled] { opacity: 0.55; cursor: not-allowed; }
      .co-btn-primary { background: #B22222; border-color:#B22222; color:white; }
      .co-btn-primary:hover:not(:disabled) { background:#8B0000; }
      .co-modal-overlay { position: fixed; top:0; left:0; width:100%; height:100%; background: rgba(0,0,0,0.5); z-index: 10001; display:flex; justify-content:center; align-items:center; padding: 12px; }
      .co-modal { background:white; width: 100%; max-width: 640px; border-radius: 10px; box-shadow: 0 4px 20px rgba(0,0,0,0.3); overflow:hidden; }
      .co-modal-header { padding: 16px 18px; border-bottom: 2px solid #B22222; display:flex; align-items:flex-start; justify-content:space-between; gap:12px; }
      .co-modal-title { margin: 0; font-size: 18px; color:#B22222; font-weight: 800; }
      .co-modal-body { padding: 16px 18px; }
      .co-form-grid { display:grid; grid-template-columns: 1fr; gap: 12px; }
      .co-field label { display:block; font-weight: 700; color:#495057; margin-bottom: 6px; font-size: 13px; }
      .co-field input, .co-field select, .co-field textarea {
        width:100%; padding: 10px; border: 2px solid #dee2e6; border-radius: 8px; background:white; font-size: 14px;
      }
      .co-field textarea { resize: vertical; min-height: 100px; }
      .co-field-row { display:grid; grid-template-columns: 1fr 2fr auto; gap: 10px; align-items:center; margin-top: 8px; }
      .co-field-row input, .co-field-row select { width:100%; }
      .co-row-remove { padding: 10px 12px; border-radius: 8px; border: 1px solid #dee2e6; background:#fff; cursor:pointer; font-weight:800; }
      .co-modal-footer { padding: 14px 18px; border-top: 1px solid #e9ecef; display:flex; justify-content:flex-end; gap: 10px; align-items:center; }
      .co-message { font-size: 13px; color:#6c757d; margin-right:auto; }
      .co-warning { color:#856404; background:#fff3cd; border: 1px solid #ffeeba; padding: 10px 12px; border-radius: 8px; }
      @media (max-width: 560px) {
        .co-field-row { grid-template-columns: 1fr; }
        .co-row-remove { width:100%; }
      }
    `;
    document.head.appendChild(style);
  }

  function renderCoList(items) {
    const container = document.getElementById("changeOrdersList");
    if (!container) return;

    container.innerHTML = "";

    if (!items || items.length === 0) {
      const empty = document.createElement("div");
      empty.className = "co-row";
      empty.innerHTML = "<div style='color:#6c757d; font-weight:600;'>No change orders yet.</div>";
      container.appendChild(empty);
      return;
    }

    items.forEach((co) => {
      const row = document.createElement("div");
      row.className = "co-row";

      const submittedAt = co.submitted_at || co.created_at || "";
      const notes = co.notes || "";
      const preview = notes.length > 120 ? notes.slice(0, 117) + "..." : notes;

      row.innerHTML = `
        <div class="co-row-top">
          <div style="min-width:0;">
            <div><span class="co-status">${co.co_status || "-"}</span> <span class="co-phase">• ${co.phase || "-"}</span></div>
            <div class="co-notes-preview" title="${escapeHtml(notes)}">${escapeHtml(preview)}</div>
          </div>
          <div class="co-submitted">${submittedAt ? new Date(submittedAt).toLocaleString() : ""}</div>
        </div>
      `;
      container.appendChild(row);
    });
  }

  function escapeHtml(s) {
    return String(s || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function buildFieldChangeRow(existing) {
    const row = document.createElement("div");
    row.className = "co-field-row";

    const select = document.createElement("select");
    select.className = "co-field-name";
    select.required = true;
    FIELD_OPTIONS.forEach((opt) => {
      const o = document.createElement("option");
      o.value = opt.field_name;
      o.textContent = opt.label;
      if (existing && existing.field_name === opt.field_name) o.selected = true;
      select.appendChild(o);
    });

    const detailInput = document.createElement("input");
    detailInput.className = "co-detail-value";
    detailInput.placeholder = "Details (location / qty / notes)";
    detailInput.value = existing ? (existing.new_value ?? existing.old_value ?? "") : "";

    const removeBtn = document.createElement("button");
    removeBtn.type = "button";
    removeBtn.className = "co-row-remove";
    removeBtn.textContent = "×";
    removeBtn.onclick = () => row.remove();

    row.appendChild(select);
    row.appendChild(detailInput);
    row.appendChild(removeBtn);

    return row;
  }

  function resetChangeOrderForm() {
    currentCoId = null;

    const phaseSelect = document.getElementById("coPhase");
    const notesEl = document.getElementById("coNotes");
    const fieldChangesContainer = document.getElementById("coFieldChangesContainer");

    if (phaseSelect) {
      const defaultPhase = "During Final Measure";
      phaseSelect.value = defaultPhase;
    }

    if (notesEl) notesEl.value = "";
    if (fieldChangesContainer) fieldChangesContainer.innerHTML = "";

    const msg = document.getElementById("coFormMessage");
    if (msg) msg.innerHTML = "";
  }

  function openChangeOrderModal() {
    if (!CHANGE_ORDERS_ACTIONS_ENABLED) return;

    ensureStyles();
    const modalOverlay = document.getElementById("coModalOverlay");
    if (!modalOverlay) return;

    resetChangeOrderForm();

    modalOverlay.style.display = "flex";

    // Auto-fill read-only meta.
    const metaEl = document.getElementById("coMeasureMeta");
    const customerNameEl = document.getElementById("customerName");
    const msId = getMeasureSheetIdFromDOM();
    let customerName = customerNameEl ? (customerNameEl.textContent || "").trim() : "";
    if (!customerName) {
      const first = document.getElementById("firstName")?.value?.trim() || "";
      const last = document.getElementById("lastName")?.value?.trim() || "";
      customerName = (first || last) ? `${first} ${last}`.trim() : "";
    }
    if (metaEl) {
      metaEl.textContent = `Customer: ${customerName || "-"} | Sheet ID: ${msId || "-"}`;
    }

    // Focus notes on open for speed.
    const notesEl = document.getElementById("coNotes");
    if (notesEl) notesEl.focus();
  }

  async function loadChangeOrdersForCurrentMeasureSheet() {
    ensureStyles();
    const measureSheetId = getMeasureSheetIdFromDOM();
    if (!measureSheetId) return;

    const url = `/api/measure-sheet/${measureSheetId}/change-orders`;
    const resp = await fetch(url);
    const data = await resp.json();

    if (!data.success) return;

    const badge = document.getElementById("changeOrdersBadge");
    if (badge) {
      const count = data.open_co_count ?? 0;
      badge.textContent = `Change Orders: ${count}`;
    }

    renderCoList(data.change_orders || []);
  }

  function collectFieldChangesFromModal() {
    const container = document.getElementById("coFieldChangesContainer");
    if (!container) return [];

    const rows = Array.from(container.querySelectorAll(".co-field-row"));
    const changes = [];
    rows.forEach((r) => {
      const fieldName = r.querySelector(".co-field-name")?.value;
      const detailValue = r.querySelector(".co-detail-value")?.value;
      if (!fieldName) return;

      // Optional row: if details are blank, skip row.
      const detailIsEmpty = detailValue === null || detailValue === undefined || String(detailValue).trim() === "";
      if (detailIsEmpty) return;

      changes.push({
        field_name: fieldName,
        old_value: null,
        new_value: detailValue,
      });
    });
    return changes;
  }

  async function submitChangeOrderForm() {
    if (!CHANGE_ORDERS_ACTIONS_ENABLED) return;

    const measureSheetId = getMeasureSheetIdFromDOM();
    if (!measureSheetId) {
      showCoMessage("No measure sheet loaded.", true);
      return;
    }

    const phaseSelect = document.getElementById("coPhase");
    const notesEl = document.getElementById("coNotes");

    const phase = phaseSelect?.value;
    const notes = notesEl?.value?.trim() || "";

    if (!phase || !PHASE_OPTIONS.includes(phase)) {
      showCoMessage("Please select a valid phase.", true);
      return;
    }
    if (!notes) {
      showCoMessage("Notes are required.", true);
      return;
    }

    const submitted_by = getSubmittedByFromDOM();
    const field_changes = collectFieldChangesFromModal();

    const msgEl = document.getElementById("coFormMessage");
    if (msgEl) msgEl.innerHTML = "";

    try {
      const payload = {
        phase: phase,
        notes: notes,
        submitted_by: submitted_by,
        created_by: submitted_by,
        field_changes: field_changes,
      };

      let data;
      if (currentCoId) {
        const retryUrl = `/api/change-orders/${currentCoId}/submit`;
        const resp = await fetch(retryUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            notes: notes,
            submitted_by: submitted_by,
          }),
        });
        data = await resp.json();
      } else {
        const createUrl = `/api/measure-sheet/${measureSheetId}/change-orders`;
        const resp = await fetch(createUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        data = await resp.json();
      }

      if (!data.success) {
        showCoMessage(data.error || "Failed to submit change order.", true);
        return;
      }

      if (data.co_status === "Submitted") {
        // Close modal and refresh list.
        closeChangeOrderModal();
        await loadChangeOrdersForCurrentMeasureSheet();
      } else {
        // Email send failed; keep modal open and enable retry.
        currentCoId = data.change_order_id || currentCoId;
        showCoMessage(data.message || "Email send failed. You can retry.", false);
      }
    } catch (e) {
      showCoMessage(e.message || "Unexpected error.", true);
    }
  }

  function closeChangeOrderModal() {
    const modalOverlay = document.getElementById("coModalOverlay");
    if (!modalOverlay) return;
    modalOverlay.style.display = "none";
  }

  function showCoMessage(message, isError) {
    const msg = document.getElementById("coFormMessage");
    if (!msg) return;
    msg.innerHTML = isError ? `<div class="co-warning">${escapeHtml(message)}</div>` : `<div style="color:#856404; font-weight:700;">${escapeHtml(message)}</div>`;
  }

  function wireChangeOrdersSection() {
    const coDisabledTip = "Change orders are not available yet.";

    const addBtn = document.getElementById("addChangeOrderBtn");
    if (addBtn) {
      if (!CHANGE_ORDERS_ACTIONS_ENABLED) {
        addBtn.disabled = true;
        addBtn.setAttribute("aria-disabled", "true");
        addBtn.title = coDisabledTip;
      } else {
        addBtn.addEventListener("click", () => openChangeOrderModal());
      }
    }

    const toggleBtn = document.getElementById("toggleChangeOrdersSectionBtn");
    if (toggleBtn) {
      if (!CHANGE_ORDERS_ACTIONS_ENABLED) {
        toggleBtn.disabled = true;
        toggleBtn.setAttribute("aria-disabled", "true");
        toggleBtn.title = coDisabledTip;
      } else {
        toggleBtn.addEventListener("click", () => {
          const list = document.getElementById("changeOrdersList");
          if (!list) return;
          const isHidden = list.style.display === "none";
          list.style.display = isHidden ? "flex" : "none";
          toggleBtn.textContent = isHidden ? "Hide" : "Show";
        });
      }
    }

    const closeBtn = document.getElementById("coCloseBtn");
    if (closeBtn) {
      closeBtn.addEventListener("click", () => closeChangeOrderModal());
    }

    const submitBtn = document.getElementById("coSubmitBtn");
    if (submitBtn) {
      if (!CHANGE_ORDERS_ACTIONS_ENABLED) {
        submitBtn.disabled = true;
        submitBtn.setAttribute("aria-disabled", "true");
        submitBtn.title = coDisabledTip;
      } else {
        submitBtn.addEventListener("click", () => submitChangeOrderForm());
      }
    }

    const addFieldBtn = document.getElementById("addFieldChangeBtn");
    if (addFieldBtn) {
      if (!CHANGE_ORDERS_ACTIONS_ENABLED) {
        addFieldBtn.disabled = true;
        addFieldBtn.setAttribute("aria-disabled", "true");
        addFieldBtn.title = coDisabledTip;
      } else {
        addFieldBtn.addEventListener("click", () => {
          const container = document.getElementById("coFieldChangesContainer");
          if (!container) return;
          container.appendChild(buildFieldChangeRow(null));
        });
      }
    }
  }

  // Expose globals for existing page scripts (final_measure_sheet.js prompt).
  window.openChangeOrderModal = openChangeOrderModal;
  window.closeChangeOrderModal = closeChangeOrderModal;
  window.loadChangeOrdersForCurrentMeasureSheet = loadChangeOrdersForCurrentMeasureSheet;
  window.wireChangeOrdersUI = wireChangeOrdersSection;

  // Initialize once DOM is ready.
  document.addEventListener("DOMContentLoaded", () => {
    wireChangeOrdersSection();

    // Populate phase dropdown options once.
    const phaseSelect = document.getElementById("coPhase");
    if (phaseSelect && phaseSelect.options.length === 0) {
      PHASE_OPTIONS.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p;
        opt.textContent = p;
        phaseSelect.appendChild(opt);
      });
    }

    // If the page already has a measure sheet id, load immediately.
    const msid = getMeasureSheetIdFromDOM();
    if (msid) loadChangeOrdersForCurrentMeasureSheet();
  });
})();

