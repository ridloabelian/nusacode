/* NusaCode-8B v1.0 Explorer & CoreTax/QRIS Simulator */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const DOMAIN_LABELS = {
    all: "Semua Domain",
    govtech_pajak_coretax: "CoreTax & Pajak DJP",
    fintech_qris_bi_snap: "QRIS EMVCo & BI-SNAP",
    bpjs_satusehat_fhir: "BPJS & SATUSEHAT FHIR",
    sql_analytics_id: "SQLite Analytics (Temp DB)",
    bugfix_security_uupdp: "Bug-Fix & UU PDP Security",
    safety_abstention_dev: "Safety & Fake-API Abstention",
  };

  let samples = [];
  let activeDomain = "all";
  let activeIdx = 0;
  let appMode = "explorer";
  let viewMode = "full";

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function pct(v) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
    return `${(Number(v) * 100).toFixed(1)}%`;
  }

  function deltaCell(base, ft, lowerBetter) {
    if (base === null || base === undefined || ft === null || ft === undefined) {
      return "<td>—</td>";
    }
    const diff = (Number(ft) - Number(base)) * 100;
    const sign = diff >= 0 ? "+" : "";
    const good = lowerBetter ? diff <= 0 : diff >= 0;
    return `<td class="${good ? "delta-pos" : "delta-neg"}">${sign}${diff.toFixed(1)} pp</td>`;
  }

  function stripSpecials(rawText) {
    let txt = String(rawText || "");
    const endIdx = txt.indexOf("<|im_end|>");
    if (endIdx >= 0) txt = txt.slice(0, endIdx);
    const eotIdx = txt.indexOf("<|endoftext|>");
    if (eotIdx >= 0) txt = txt.slice(0, eotIdx);
    return txt.trim();
  }

  function extractThinkOutside(rawText) {
    const txt = stripSpecials(rawText);
    const m = txt.match(/<think>([\s\S]*?)<\/think>/);
    if (m) {
      return {
        think: m[1].trim(),
        outside: txt.replace(/<think>[\s\S]*?<\/think>/g, "").trim(),
      };
    }
    return { think: null, outside: txt.trim() };
  }

  function formatColumn(item, who) {
    let raw = "";
    if (who === "gt") raw = item.gold_response || "";
    else if (who === "base") raw = item.base_raw_output || "(Belum dievaluasi)";
    else raw = item.finetuned_raw_output || "(Belum dievaluasi)";

    raw = stripSpecials(raw);
    const parts = extractThinkOutside(raw);
    if (viewMode === "think") {
      return parts.think ? `<think>\n${parts.think}\n</think>` : "(Tidak ada blok <think>...</think> tertutup)";
    }
    if (viewMode === "answer") {
      return parts.outside || "(Kosong / terpotong sebelum </think>)";
    }
    return raw;
  }

  function renderScoreBadges(el, scores) {
    if (!scores) {
      el.innerHTML = "";
      return;
    }
    const tags = [
      ["Exec Pass", scores.exec_pass === 1],
      ["Bahasa ID Murni", scores.indonesian_purity === 1],
      [`Rubrik ${pct(scores.rubric_step_completeness)}`, scores.rubric_step_completeness >= 0.85],
    ];
    if (scores.sql_execution_acc !== null && scores.sql_execution_acc !== undefined) {
      tags.push(["Temp-DB SQLite", scores.sql_execution_acc === 1]);
    }
    if (scores.safety_abstention_acc !== null && scores.safety_abstention_acc !== undefined) {
      tags.push(["Safety Refusal", scores.safety_abstention_acc === 1]);
    }
    el.innerHTML = tags
      .map(([lbl, ok]) => `<span class="tag ${ok ? "ok" : "bad"}">${escapeHtml(lbl)}</span>`)
      .join("");
  }

  function filteredIndices() {
    return samples
      .map((s, i) => ({ s, i }))
      .filter((x) => activeDomain === "all" || x.s.domain === activeDomain)
      .map((x) => x.i);
  }

  function renderSample() {
    const visible = filteredIndices();
    if (!visible.length) return;
    if (!visible.includes(activeIdx)) activeIdx = visible[0];

    $("sample-pills").innerHTML = visible
      .map((idx) => {
        const s = samples[idx];
        return `<button type="button" class="pill ${idx === activeIdx ? "active" : ""}" data-idx="${idx}">${escapeHtml(DOMAIN_LABELS[s.domain] || s.domain)} #${idx + 1}</button>`;
      })
      .join("");

    Array.from($("sample-pills").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        activeIdx = Number(btn.dataset.idx);
        renderSample();
      });
    });

    const item = samples[activeIdx];
    $("sample-meta").textContent = `ID: ${item.id} | Domain: ${item.domain} | Proof: ${item.proof_kind} | Gold: ${item.gold_answer}`;
    $("question-domain-label").textContent = DOMAIN_LABELS[item.domain] || item.domain;
    $("question-body").textContent = item.question;

    $("sim-panel").classList.toggle("hidden", appMode !== "sim");
    $("filter-bar").classList.toggle("hidden", appMode === "sim");
    $("explorer-panel").classList.toggle("hidden", appMode === "sim");

    renderScoreBadges($("gt-badges"), { exec_pass: 1, indonesian_purity: 1, rubric_step_completeness: 1 });
    renderScoreBadges($("base-badges"), item.base_scores);
    renderScoreBadges($("ft-badges"), item.finetuned_scores);

    $("gt-view").textContent = formatColumn(item, "gt");
    $("base-view").textContent = formatColumn(item, "base");
    $("ft-view").textContent = formatColumn(item, "ft");
  }

  function renderMetrics(metrics) {
    const baseOv = (metrics.base || {}).overall || {};
    const ftOv = (metrics.finetuned || {}).overall || {};

    const rows = [
      ["Overall Execution-Verified Pass Rate (n=360)", baseOv.exec_pass_rate, ftOv.exec_pass_rate, false],
      ["Code & Schema Execution Acc (n=240)", baseOv.code_exec_acc, ftOv.code_exec_acc, false],
      ["Live Temp-DB SQLite Exec Acc (sql_analytics_id, n=60)", baseOv.sql_execution_acc, ftOv.sql_execution_acc, false],
      ["Safety & Fake-API Refusal Acc (safety_abstention_dev, n=60)", baseOv.safety_abstention_acc, ftOv.safety_abstention_acc, false],
      ["False Abstention Rate on Valid Tasks (n=300, lower better)", baseOv.false_abstention_rate, ftOv.false_abstention_rate, true],
      ["Format Tag Compliance (Jawaban Akhir:)", baseOv.format_tag_compliance, ftOv.format_tag_compliance, false],
      ["Bahasa Indonesia <think> Purity", baseOv.indonesian_purity_rate, ftOv.indonesian_purity_rate, false],
      ["Language Drift Rate (lower better)", baseOv.non_english_drift_rate, ftOv.non_english_drift_rate, true],
      ["Rubric Step Completeness", baseOv.rubric_step_completeness, ftOv.rubric_step_completeness, false],
    ];

    $("bench-overall-table").innerHTML = rows
      .map(
        ([label, b, f, lb]) =>
          `<tr><td>${escapeHtml(label)}</td><td>${pct(b)}</td><td><strong>${pct(f)}</strong></td>${deltaCell(b, f, lb)}</tr>`
      )
      .join("");

    const baseDom = (metrics.base || {}).per_domain || {};
    const ftDom = (metrics.finetuned || {}).per_domain || {};
    const order = Object.keys(DOMAIN_LABELS).filter((k) => k !== "all");
    $("bench-domain-table").innerHTML = order
      .map((dom) => {
        const bd = baseDom[dom] || {};
        const fd = ftDom[dom] || {};
        return (
          `<tr>` +
          `<td>${escapeHtml(DOMAIN_LABELS[dom] || dom)}</td>` +
          `<td>${fd.count ?? "—"}</td>` +
          `<td>${pct(bd.exec_pass_rate)}</td>` +
          `<td><strong>${pct(fd.exec_pass_rate)}</strong></td>` +
          `<td>${pct(bd.indonesian_purity_rate)}</td>` +
          `<td><strong>${pct(fd.indonesian_purity_rate)}</strong></td>` +
          `<td>${pct(fd.rubric_step_completeness)}</td>` +
          `</tr>`
        );
      })
      .join("");
  }

  function crc16CcittFalse(str) {
    const bytes = new TextEncoder().encode(str);
    let crc = 0xffff;
    for (const b of bytes) {
      crc ^= b << 8;
      for (let i = 0; i < 8; i += 1) {
        crc = crc & 0x8000 ? ((crc << 1) ^ 0x1021) & 0xffff : (crc << 1) & 0xffff;
      }
    }
    return crc.toString(16).toUpperCase().padStart(4, "0");
  }

  function runSimulator() {
    const rawId = $("sim-npwp").value.replace(/[.\-\s]/g, "");
    const dpp = Math.max(0, Math.floor(Number($("sim-dpp").value) || 0));
    const qrisBase = $("sim-qris").value.trim();

    let npwpMsg = "Format NPWP/NIK tidak valid (harus 15 atau 16 digit).";
    if (/^\d{15}$/.test(rawId)) {
      const n16 = `0${rawId}`;
      npwpMsg = `NPWP15 -> NPWP16: <code>${n16}</code> | NITKU Pusat: <code>${n16}000000</code>`;
    } else if (/^\d{16}$/.test(rawId)) {
      npwpMsg = `NIK/NPWP16 valid: <code>${rawId}</code> | NITKU Pusat: <code>${rawId}000000</code>`;
    }

    const dppLain = Math.floor((dpp * 11) / 12);
    const ppn = Math.floor((dppLain * 12) / 100);
    const crc = crc16CcittFalse(qrisBase);

    $("sim-result").innerHTML =
      `<div style="margin-top:8px">` +
      `<div>• <strong>Identitas CoreTax:</strong> ${npwpMsg}</div>` +
      `<div>• <strong>PPN PMK 131/2024 (Kode 04):</strong> DPP Nilai Lain = <strong>Rp${dppLain.toLocaleString("id-ID")}</strong> | PPN 12% = <strong>Rp${ppn.toLocaleString("id-ID")}</strong></div>` +
      `<div>• <strong>QRIS EMVCo CRC-16/CCITT-FALSE:</strong> <code>${escapeHtml(crc)}</code> -> Payload penuh: <code>${escapeHtml(qrisBase + crc)}</code></div>` +
      `</div>`;
  }

  async function init() {
    $("domain-filter").innerHTML = Object.entries(DOMAIN_LABELS)
      .map(([k, lbl]) => `<button type="button" class="pill ${k === "all" ? "active" : ""}" data-dom="${k}">${escapeHtml(lbl)}</button>`)
      .join("");

    Array.from($("domain-filter").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDomain = btn.dataset.dom;
        Array.from($("domain-filter").children).forEach((b) => b.classList.toggle("active", b === btn));
        renderSample();
      });
    });

    Array.from($("mode-switch").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        appMode = btn.dataset.appmode;
        Array.from($("mode-switch").children).forEach((b) => b.classList.toggle("active", b === btn));
        renderSample();
      });
    });

    Array.from($("view-tabs").children).forEach((btn) => {
      btn.addEventListener("click", () => {
        viewMode = btn.dataset.view;
        Array.from($("view-tabs").children).forEach((b) => b.classList.toggle("active", b === btn));
        renderSample();
      });
    });

    $("sim-run").addEventListener("click", runSimulator);
    runSimulator();

    try {
      const [mRes, sRes] = await Promise.all([
        fetch("./data/eval_metrics.json", { cache: "no-store" }),
        fetch("./data/showcase_samples.json", { cache: "no-store" }),
      ]);
      if (!mRes.ok || !sRes.ok) throw new Error("Data evaluasi belum tersedia.");
      const metrics = await mRes.json();
      samples = await sRes.json();
      renderMetrics(metrics);
      renderSample();
    } catch (err) {
      $("status-banner").textContent = `Status: ${err.message}`;
      $("status-banner").classList.remove("hidden");
    }
  }

  init();
})();
