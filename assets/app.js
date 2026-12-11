(() => {
  "use strict";

  const STORAGE_KEY = "feedback_lens_records_v1";
  const DATA_URL = "./FEEDBACK-LENS/feedback.json";
  const VALID_STATUSES = ["New", "Under Review", "Resolved"];

  const PAGE_TITLES = {
    dashboard: "Dashboard",
    submit: "Submit Feedback",
    manage: "Manage Feedback",
    analytics: "Analytics",
    priority: "Priority & Export",
  };

  const state = {
    records: [],
    currentPage: "dashboard",
    selectedRating: 5,
    selectedRecordId: null,
    priorityFilter: "All",
    charts: {},
  };

  // ==================================================
  // UTILITIES & DOMAIN LOGIC
  // ==================================================

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function validRating(value) {
    return Number.isInteger(value) && value >= 1 && value <= 5;
  }

  function toRating(value) {
    const num = Number(value);
    return Number.isInteger(num) && num >= 1 && num <= 5 ? num : null;
  }

  function getPriority(rating) {
    const r = toRating(rating);
    if (r === 1 || r === 2) return "High";
    if (r === 3) return "Medium";
    if (r === 4 || r === 5) return "Low";
    return "Unknown";
  }

  function getSentiment(rating) {
    const r = toRating(rating);
    if (r === 1 || r === 2) return "Negative";
    if (r === 3) return "Neutral";
    if (r === 4 || r === 5) return "Positive";
    return "Unknown";
  }

  function priorityBadge(priority) {
    const cls =
      priority === "High"
        ? "badge-high"
        : priority === "Medium"
          ? "badge-medium"
          : "badge-low";
    return `<span class="badge ${cls}">${escapeHtml(priority)}</span>`;
  }

  function getNextFeedbackId(records) {
    let maxNum = 0;
    for (const item of records) {
      if (item && typeof item.id === "string" && /^FB\d+$/.test(item.id)) {
        const num = parseInt(item.id.slice(2), 10);
        if (num > maxNum) maxNum = num;
      }
    }
    return `FB${String(maxNum + 1).padStart(3, "0")}`;
  }

  function todayIso() {
    const d = new Date();
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, "0");
    const dd = String(d.getDate()).padStart(2, "0");
    return `${yyyy}-${mm}-${dd}`;
  }

  function showToast(message, isError = false) {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = `toast${isError ? " error" : ""}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(8px)";
      toast.style.transition = "all 0.2s ease";
      setTimeout(() => toast.remove(), 220);
    }, 3200);
  }

  // ==================================================
  // STORAGE
  // ==================================================

  function saveRecords(records) {
    state.records = records;
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
    } catch {
      // Ignore storage quota errors in restricted browsing modes
    }
  }

  async function fetchSeedRecords() {
    const res = await fetch(DATA_URL, { cache: "no-store" });
    if (!res.ok) throw new Error("Failed to load feedback.json");
    const data = await res.json();
    return Array.isArray(data) ? data : [];
  }

  async function loadInitialRecords() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed)) {
          state.records = parsed;
          return;
        }
      }
    } catch {
      // Fall back to seed JSON
    }

    try {
      const seed = await fetchSeedRecords();
      saveRecords(seed);
    } catch {
      state.records = [];
      showToast("Could not fetch initial demo records.", true);
    }
  }

  // ==================================================
  // ANALYTICS CALCULATIONS
  // ==================================================

  function getDashboardMetrics(records) {
    const total = records.length;
    const ratings = records.map((r) => toRating(r.rating)).filter((r) => r !== null);
    const avg = ratings.length
      ? Number((ratings.reduce((a, b) => a + b, 0) / ratings.length).toFixed(2))
      : 0;
    const underReview = records.filter((r) => r.status === "Under Review").length;
    const needsAttention = records.filter((r) => r.needs_attention === true).length;
    const resolved = records.filter((r) => r.status === "Resolved").length;
    return { total, avg, underReview, needsAttention, resolved };
  }

  function getRatingDistribution(records) {
    const counts = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 };
    for (const r of records) {
      const val = toRating(r.rating);
      if (val !== null) counts[val] += 1;
    }
    return counts;
  }

  function getCategoryComparison(records) {
    const grouped = new Map();
    for (const r of records) {
      const cat = typeof r.category === "string" ? r.category.trim() : "";
      const rating = toRating(r.rating);
      if (!cat || rating === null) continue;
      if (!grouped.has(cat)) grouped.set(cat, []);
      grouped.get(cat).push(rating);
    }

    const rows = [];
    for (const [category, vals] of grouped.entries()) {
      const avg = Number((vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(2));
      const low = vals.filter((v) => v <= 2).length;
      rows.push({
        category,
        average: avg,
        total: vals.length,
        lowCount: low,
      });
    }

    rows.sort((a, b) => b.average - a.average);
    return rows;
  }

  function detectWeakestCategory(records) {
    const rows = getCategoryComparison(records);
    if (!rows.length) {
      return {
        hasData: false,
        category: "No data",
        average: 0,
        total: 0,
        lowCount: 0,
        reason: "No feedback records available for analysis.",
      };
    }

    const weakest = rows[rows.length - 1];
    let reason;
    if (weakest.average < 2) {
      reason = `Critical issue: ${weakest.category} has an average rating of ${weakest.average}/5. Out of ${weakest.total} records, ${weakest.lowCount} are low-rated (1-2 stars). Immediate improvement action required.`;
    } else if (weakest.average < 3) {
      reason = `Needs improvement: ${weakest.category} has an average rating of ${weakest.average}/5. With ${weakest.lowCount} low-rated feedback out of ${weakest.total} records, customer satisfaction is below acceptable levels.`;
    } else {
      reason = `${weakest.category} has the lowest average rating at ${weakest.average}/5. While not critical, there are ${weakest.lowCount} low-rated responses. Consider targeted improvements.`;
    }

    return { hasData: true, ...weakest, reason };
  }

  function getSentimentCounts(records) {
    const counts = { Positive: 0, Neutral: 0, Negative: 0 };
    for (const r of records) {
      const s = getSentiment(r.rating);
      if (s in counts) counts[s] += 1;
    }
    return counts;
  }

  function calculateTrends(records) {
    const grouped = new Map();
    for (const r of records) {
      const dateStr = String(r.date || "").trim();
      const rating = toRating(r.rating);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(dateStr) || rating === null) continue;
      if (!grouped.has(dateStr)) grouped.set(dateStr, []);
      grouped.get(dateStr).push(rating);
    }

    const dates = Array.from(grouped.keys()).sort();
    const volumes = dates.map((d) => grouped.get(d).length);
    const averages = dates.map((d) => {
      const vals = grouped.get(d);
      return Number((vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(2));
    });

    if (dates.length < 2) {
      return {
        hasData: false,
        dates,
        volumes,
        averages,
        direction: "insufficient_data",
        observation: "At least two different dates are required for trend analysis.",
      };
    }

    const third = Math.max(1, Math.floor(averages.length / 3));
    const firstSlice = averages.slice(0, third);
    const lastSlice = averages.slice(-third);
    const firstAvg = firstSlice.reduce((a, b) => a + b, 0) / firstSlice.length;
    const lastAvg = lastSlice.reduce((a, b) => a + b, 0) / lastSlice.length;
    const diff = lastAvg - firstAvg;

    let direction = "stable";
    let observation = `Customer satisfaction is relatively stable (variation: ${Math.abs(diff).toFixed(2)} points).`;
    if (diff > 0.3) {
      direction = "improving";
      observation = `Customer satisfaction is improving! Average rating increased by ${Math.abs(diff).toFixed(2)} points.`;
    } else if (diff < -0.3) {
      direction = "declining";
      observation = `Concern: Customer satisfaction is declining. Average rating decreased by ${Math.abs(diff).toFixed(2)} points.`;
    }

    return {
      hasData: true,
      dates,
      volumes,
      averages,
      direction,
      observation,
      firstAvg: Number(firstAvg.toFixed(2)),
      lastAvg: Number(lastAvg.toFixed(2)),
      change: Number(diff.toFixed(2)),
    };
  }

  // ==================================================
  // CHARTS (Chart.js)
  // ==================================================

  function upsertChart(canvasId, config) {
    if (typeof window.Chart !== "function") return;
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    if (state.charts[canvasId]) {
      state.charts[canvasId].destroy();
    }
    state.charts[canvasId] = new window.Chart(canvas, config);
  }

  const baseChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 420, easing: "easeOutQuart" },
    plugins: {
      legend: { labels: { color: "#A8BDB0", font: { family: "Inter, sans-serif" } } },
      tooltip: {
        backgroundColor: "#26332D",
        titleColor: "#DAF1DE",
        bodyColor: "#DAF1DE",
        borderColor: "#35443B",
        borderWidth: 1,
        padding: 10,
      },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: { color: "#A8BDB0" },
        border: { color: "#35443B" },
      },
      y: {
        beginAtZero: true,
        grid: { color: "rgba(142, 182, 155, 0.14)" },
        ticks: { color: "#A8BDB0", precision: 0 },
        border: { color: "#35443B" },
      },
    },
  };

  function renderRatingBarChart(canvasId, records) {
    const counts = getRatingDistribution(records);
    upsertChart(canvasId, {
      type: "bar",
      data: {
        labels: ["1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"],
        datasets: [
          {
            label: "Feedback Count",
            data: [counts[1], counts[2], counts[3], counts[4], counts[5]],
            backgroundColor: ["#496456", "#496456", "#557D65", "#6F9B7D", "#8EB69B"],
            borderRadius: 6,
            borderSkipped: false,
          },
        ],
      },
      options: {
        ...baseChartOptions,
        plugins: { ...baseChartOptions.plugins, legend: { display: false } },
      },
    });
  }

  // ==================================================
  // RENDER HELPERS
  // ==================================================

  function metricCardHtml(label, value, sub = "") {
    return `
      <div class="metric-card">
        <div class="metric-label">${escapeHtml(label)}</div>
        <div class="metric-value">${escapeHtml(value)}</div>
        ${sub ? `<div class="metric-sub">${escapeHtml(sub)}</div>` : ""}
      </div>
    `;
  }

  // ==================================================
  // PAGE RENDERERS
  // ==================================================

  function renderDashboard() {
    const records = state.records;
    const m = getDashboardMetrics(records);

    document.getElementById("dashboard-metrics").innerHTML = [
      metricCardHtml("Total Feedback", m.total),
      metricCardHtml("Average Rating", `${m.avg}/5`),
      metricCardHtml("Under Review", m.underReview),
      metricCardHtml("Needs Attention", m.needsAttention),
      metricCardHtml("Resolved", m.resolved),
    ].join("");

    const latest = [...records]
      .sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")))
      .slice(0, 5);

    const listEl = document.getElementById("latest-feedback-list");
    if (!latest.length) {
      listEl.innerHTML = `<div class="empty-state">No feedback available yet. Click <strong>Submit Feedback</strong> to add the first record.</div>`;
    } else {
      listEl.innerHTML = latest
        .map((item) => {
          const priority = getPriority(item.rating);
          const attention = item.needs_attention
            ? `<span class="badge badge-attention">⚑ Attention</span>`
            : "";
          return `
            <article class="feedback-item-card">
              <div class="feedback-card-top">
                <span class="feedback-author">${escapeHtml(item.name || "Customer")}</span>
                ${priorityBadge(priority)}
              </div>
              <div class="feedback-meta">
                ${escapeHtml(item.category || "Uncategorised")} · ${escapeHtml(item.rating)}/5 ★ · ${escapeHtml(item.date || "")}
              </div>
              <p class="feedback-comment">${escapeHtml(item.comment || "No comment provided.")}</p>
              <div class="feedback-card-foot">
                <span class="badge">${escapeHtml(item.id || "")} · ${escapeHtml(item.status || "New")}</span>
                ${attention}
              </div>
            </article>
          `;
        })
        .join("");
    }

    renderRatingBarChart("chart-dashboard-ratings", records);
  }

  function getFilteredRecords() {
    const keyword = document.getElementById("filter-search").value.trim().toLowerCase();
    const rating = document.getElementById("filter-rating").value;
    const category = document.getElementById("filter-category").value;
    const status = document.getElementById("filter-status").value;
    const priority = document.getElementById("filter-priority").value;
    const attention = document.getElementById("filter-attention").value;
    const sortOrder = document.getElementById("filter-sort").value;

    const filtered = state.records.filter((r) => {
      if (keyword) {
        const hay = [r.id, r.name, r.category, r.comment]
          .map((v) => String(v || "").toLowerCase())
          .join(" ");
        if (!hay.includes(keyword)) return false;
      }
      if (rating !== "All" && String(toRating(r.rating)) !== rating) return false;
      if (category !== "All" && String(r.category || "").trim() !== category) return false;
      if (status !== "All" && String(r.status || "New") !== status) return false;
      if (priority !== "All" && getPriority(r.rating) !== priority) return false;
      if (attention === "Yes" && r.needs_attention !== true) return false;
      if (attention === "No" && r.needs_attention === true) return false;
      return true;
    });

    filtered.sort((a, b) => {
      const da = String(a.date || "");
      const db = String(b.date || "");
      return sortOrder === "newest" ? db.localeCompare(da) : da.localeCompare(db);
    });

    return filtered;
  }

  function renderManagePage() {
    const records = state.records;
    const total = records.length;
    const attentionCount = records.filter((r) => r.needs_attention === true).length;
    const unresolvedCount = records.filter((r) => (r.status || "New") !== "Resolved").length;

    document.getElementById("manage-metrics").innerHTML = [
      metricCardHtml("Total Feedback", total),
      metricCardHtml("Needs Attention", attentionCount),
      metricCardHtml("Unresolved", unresolvedCount),
    ].join("");

    // Populate category filter dynamically while keeping selection
    const catSelect = document.getElementById("filter-category");
    const prevCat = catSelect.value;
    const uniqueCats = Array.from(
      new Set(records.map((r) => String(r.category || "").trim()).filter(Boolean))
    ).sort();
    catSelect.innerHTML =
      `<option value="All">All</option>` +
      uniqueCats.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join("");
    if (uniqueCats.includes(prevCat)) catSelect.value = prevCat;

    const visible = getFilteredRecords();
    document.getElementById("manage-result-count").textContent =
      `Showing ${visible.length} of ${total} records`;

    const tableWrap = document.getElementById("manage-table-container");
    if (!visible.length) {
      tableWrap.innerHTML = `<div class="empty-state">No feedback matches these filters.</div>`;
    } else {
      tableWrap.innerHTML = `
        <table class="data-table clickable">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Category</th>
              <th>Rating</th>
              <th>Status</th>
              <th>Date</th>
              <th>Priority</th>
              <th>Sentiment</th>
              <th>Attention</th>
            </tr>
          </thead>
          <tbody>
            ${visible
              .map((r) => {
                const priority = getPriority(r.rating);
                const sentiment = getSentiment(r.rating);
                const selectedClass = r.id === state.selectedRecordId ? "selected-row" : "";
                return `
                  <tr class="${selectedClass}" data-record-id="${escapeHtml(r.id)}">
                    <td><strong>${escapeHtml(r.id)}</strong></td>
                    <td>${escapeHtml(r.name)}</td>
                    <td>${escapeHtml(r.category)}</td>
                    <td>${escapeHtml(r.rating)}/5</td>
                    <td>${escapeHtml(r.status || "New")}</td>
                    <td>${escapeHtml(r.date)}</td>
                    <td>${priorityBadge(priority)}</td>
                    <td>${escapeHtml(sentiment)}</td>
                    <td>${r.needs_attention ? "Yes" : "No"}</td>
                  </tr>
                `;
              })
              .join("")}
          </tbody>
        </table>
      `;
    }

    renderInspector();
  }

  function renderInspector() {
    const selectEl = document.getElementById("inspector-select-id");
    const bodyEl = document.getElementById("inspector-body");
    const records = state.records;

    if (!records.length) {
      selectEl.innerHTML = "";
      bodyEl.innerHTML = `<div class="empty-state">No feedback records available.</div>`;
      return;
    }

    if (!state.selectedRecordId || !records.some((r) => r.id === state.selectedRecordId)) {
      state.selectedRecordId = records[0].id;
    }

    selectEl.innerHTML = records
      .map(
        (r) =>
          `<option value="${escapeHtml(r.id)}">${escapeHtml(r.id)} — ${escapeHtml(r.name)}</option>`
      )
      .join("");
    selectEl.value = state.selectedRecordId;

    const rec = records.find((r) => r.id === state.selectedRecordId);
    if (!rec) return;

    const flagged = rec.needs_attention === true;
    const priority = getPriority(rec.rating);
    const sentiment = getSentiment(rec.rating);

    bodyEl.innerHTML = `
      <div class="inspector-details">
        <div class="detail-grid">
          <div class="detail-item"><span>Feedback ID</span><strong>${escapeHtml(rec.id)}</strong></div>
          <div class="detail-item"><span>Customer</span><strong>${escapeHtml(rec.name)}</strong></div>
          <div class="detail-item"><span>Category</span><strong>${escapeHtml(rec.category)}</strong></div>
          <div class="detail-item"><span>Date</span><strong>${escapeHtml(rec.date)}</strong></div>
          <div class="detail-item"><span>Rating</span><strong>${escapeHtml(rec.rating)}/5</strong></div>
          <div class="detail-item"><span>Priority</span><strong>${escapeHtml(priority)}</strong></div>
          <div class="detail-item"><span>Sentiment</span><strong>${escapeHtml(sentiment)}</strong></div>
          <div class="detail-item"><span>Status</span><strong>${escapeHtml(rec.status || "New")}</strong></div>
        </div>

        <div class="comment-box">${escapeHtml(rec.comment || "")}</div>

        <div class="attention-banner">
          ${flagged ? "⚑ This feedback is marked as Needs Attention." : "ℹ This feedback is not currently flagged."}
        </div>

        <button id="toggle-attention-btn" class="btn ${flagged ? "btn-secondary" : "btn-primary"} btn-block" type="button">
          ${flagged ? "Remove Needs Attention" : "Mark as Needs Attention"}
        </button>

        <div class="section-divider"></div>

        <div class="field-group">
          <label for="inspector-status-select">Update workflow status</label>
          <select id="inspector-status-select">
            ${VALID_STATUSES.map(
              (s) =>
                `<option value="${s}" ${rec.status === s ? "selected" : ""}>${s}</option>`
            ).join("")}
          </select>
        </div>

        <button id="save-status-btn" class="btn btn-primary btn-block" type="button">
          Save Status
        </button>

        <div class="section-divider"></div>

        <label class="confirm-row">
          <input id="confirm-delete-cb" type="checkbox" />
          <span>I confirm I want to delete ${escapeHtml(rec.id)}</span>
        </label>

        <button id="delete-record-btn" class="btn btn-danger btn-block" type="button" disabled>
          Delete Selected Feedback
        </button>
      </div>
    `;

    document.getElementById("toggle-attention-btn").addEventListener("click", () => {
      const updated = state.records.map((item) =>
        item.id === rec.id ? { ...item, needs_attention: !flagged } : item
      );
      saveRecords(updated);
      showToast(flagged ? "Attention flag removed." : "Marked as Needs Attention.");
      renderAll();
    });

    document.getElementById("save-status-btn").addEventListener("click", () => {
      const newStatus = document.getElementById("inspector-status-select").value;
      const updated = state.records.map((item) =>
        item.id === rec.id ? { ...item, status: newStatus } : item
      );
      saveRecords(updated);
      showToast(`Status updated to ${newStatus}.`);
      renderAll();
    });

    const delCb = document.getElementById("confirm-delete-cb");
    const delBtn = document.getElementById("delete-record-btn");
    delCb.addEventListener("change", () => {
      delBtn.disabled = !delCb.checked;
    });
    delBtn.addEventListener("click", () => {
      const updated = state.records.filter((item) => item.id !== rec.id);
      saveRecords(updated);
      state.selectedRecordId = updated[0]?.id ?? null;
      showToast(`Deleted feedback ${rec.id}.`);
      renderAll();
    });
  }

  function renderAnalyticsPage() {
    const records = state.records;
    const m = getDashboardMetrics(records);

    document.getElementById("analytics-metrics").innerHTML = [
      metricCardHtml("Total Feedback", m.total),
      metricCardHtml("Average Rating", `${m.avg}/5`),
      metricCardHtml("Under Review", m.underReview),
      metricCardHtml("Needs Attention", m.needsAttention),
    ].join("");

    renderRatingBarChart("chart-analytics-ratings", records);

    const catRows = getCategoryComparison(records);
    upsertChart("chart-analytics-categories", {
      type: "bar",
      data: {
        labels: catRows.map((c) => c.category),
        datasets: [
          {
            label: "Average Rating",
            data: catRows.map((c) => c.average),
            backgroundColor: "#8EB69B",
            borderRadius: 6,
            borderSkipped: false,
          },
        ],
      },
      options: {
        ...baseChartOptions,
        plugins: { ...baseChartOptions.plugins, legend: { display: false } },
        scales: {
          ...baseChartOptions.scales,
          y: { ...baseChartOptions.scales.y, max: 5, ticks: { color: "#A8BDB0", stepSize: 1 } },
        },
      },
    });

    const sentiments = getSentimentCounts(records);
    upsertChart("chart-analytics-sentiment", {
      type: "doughnut",
      data: {
        labels: ["Positive", "Neutral", "Negative"],
        datasets: [
          {
            data: [sentiments.Positive, sentiments.Neutral, sentiments.Negative],
            backgroundColor: ["#8EB69B", "#4F8B70", "#235347"],
            borderColor: "#191F1D",
            borderWidth: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "58%",
        plugins: {
          legend: {
            position: "bottom",
            labels: { color: "#DAF1DE", padding: 16 },
          },
        },
      },
    });

    const weakest = detectWeakestCategory(records);
    const weaknessEl = document.getElementById("weakness-summary");
    if (!weakest.hasData) {
      weaknessEl.innerHTML = `<div class="empty-state">${escapeHtml(weakest.reason)}</div>`;
    } else {
      weaknessEl.innerHTML = `
        <div class="weakness-box">
          <div class="metrics-grid metrics-3">
            ${metricCardHtml("Weakest Category", weakest.category, `${weakest.average}/5`)}
            ${metricCardHtml("Total Records", weakest.total)}
            ${metricCardHtml("Low-Rated (1–2 ★)", weakest.lowCount)}
          </div>
          <div class="insight-callouts">${escapeHtml(weakest.reason)}</div>
        </div>
      `;
    }

    const compEl = document.getElementById("category-comparison-table");
    if (!catRows.length) {
      compEl.innerHTML = `<div class="empty-state">Not enough data for category comparison.</div>`;
    } else {
      compEl.innerHTML = `
        <table class="data-table">
          <thead>
            <tr>
              <th>Category</th>
              <th>Average Rating</th>
              <th>Total Records</th>
              <th>Low-Rated (1–2 Stars)</th>
            </tr>
          </thead>
          <tbody>
            ${catRows
              .map(
                (r) => `
                <tr>
                  <td><strong>${escapeHtml(r.category)}</strong></td>
                  <td>${escapeHtml(r.average)}/5</td>
                  <td>${escapeHtml(r.total)}</td>
                  <td>${escapeHtml(r.lowCount)}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      `;
    }

    const trend = calculateTrends(records);
    document.getElementById("trend-observation").textContent = trend.observation;
    const badgeEl = document.getElementById("trend-badge");
    if (trend.direction === "improving") {
      badgeEl.className = "badge badge-low";
      badgeEl.textContent = "▲ Improving";
    } else if (trend.direction === "declining") {
      badgeEl.className = "badge badge-high";
      badgeEl.textContent = "▼ Declining";
    } else if (trend.direction === "stable") {
      badgeEl.className = "badge badge-medium";
      badgeEl.textContent = "● Stable";
    } else {
      badgeEl.className = "badge";
      badgeEl.textContent = "Insufficient Data";
    }

    const trendMetricsEl = document.getElementById("trend-metrics");
    if (!trend.hasData) {
      trendMetricsEl.innerHTML = "";
      return;
    }

    trendMetricsEl.innerHTML = [
      metricCardHtml("First Period Average", `${trend.firstAvg}/5`),
      metricCardHtml("Last Period Average", `${trend.lastAvg}/5`),
      metricCardHtml("Change", `${trend.change >= 0 ? "+" : ""}${trend.change.toFixed(2)}`),
    ].join("");

    upsertChart("chart-trend-volume", {
      type: "line",
      data: {
        labels: trend.dates,
        datasets: [
          {
            label: "Feedback Volume",
            data: trend.volumes,
            borderColor: "#8EB69B",
            backgroundColor: "rgba(142, 182, 155, 0.14)",
            fill: true,
            tension: 0.3,
            pointRadius: 4,
            pointBackgroundColor: "#DAF1DE",
          },
        ],
      },
      options: baseChartOptions,
    });

    upsertChart("chart-trend-rating", {
      type: "line",
      data: {
        labels: trend.dates,
        datasets: [
          {
            label: "Average Rating",
            data: trend.averages,
            borderColor: "#8EB69B",
            backgroundColor: "rgba(142, 182, 155, 0.14)",
            fill: true,
            tension: 0.3,
            pointRadius: 4,
            pointBackgroundColor: "#DAF1DE",
          },
        ],
      },
      options: {
        ...baseChartOptions,
        scales: {
          ...baseChartOptions.scales,
          y: { ...baseChartOptions.scales.y, max: 5, ticks: { color: "#A8BDB0", stepSize: 1 } },
        },
      },
    });
  }

  function renderPriorityPage() {
    const records = state.records;
    const grouped = { High: [], Medium: [], Low: [] };
    for (const r of records) {
      const p = getPriority(r.rating);
      if (p in grouped) grouped[p].push(r);
    }

    document.getElementById("priority-metrics").innerHTML = [
      metricCardHtml("High Priority (1–2 ★)", grouped.High.length),
      metricCardHtml("Medium Priority (3 ★)", grouped.Medium.length),
      metricCardHtml("Low Priority (4–5 ★)", grouped.Low.length),
    ].join("");

    const order =
      state.priorityFilter === "All"
        ? ["High", "Medium", "Low"]
        : [state.priorityFilter];

    const container = document.getElementById("priority-sections");
    container.innerHTML = order
      .map((level) => {
        const items = grouped[level];
        const title =
          level === "High"
            ? "High Priority Complaints"
            : level === "Medium"
              ? "Medium Priority Feedback"
              : "Low Priority Feedback";

        const body = items.length
          ? `
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Category</th>
                    <th>Rating</th>
                    <th>Comment</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th>Priority</th>
                  </tr>
                </thead>
                <tbody>
                  ${items
                    .map(
                      (r) => `
                      <tr>
                        <td><strong>${escapeHtml(r.id)}</strong></td>
                        <td>${escapeHtml(r.name)}</td>
                        <td>${escapeHtml(r.category)}</td>
                        <td>${escapeHtml(r.rating)}/5</td>
                        <td>${escapeHtml(r.comment)}</td>
                        <td>${escapeHtml(r.date)}</td>
                        <td>${escapeHtml(r.status || "New")}</td>
                        <td>${priorityBadge(level)}</td>
                      </tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>`
          : `<div class="empty-state">No ${level.toLowerCase()}-priority records.</div>`;

        return `
          <div class="panel">
            <div class="panel-header">
              <h2 class="panel-title">${title}</h2>
              ${priorityBadge(level)}
            </div>
            ${body}
          </div>
        `;
      })
      .join("");
  }

  function renderCurrentPage() {
    if (state.currentPage === "dashboard") renderDashboard();
    else if (state.currentPage === "manage") renderManagePage();
    else if (state.currentPage === "analytics") renderAnalyticsPage();
    else if (state.currentPage === "priority") renderPriorityPage();
  }

  function renderAll() {
    renderCurrentPage();
  }

  // ==================================================
  // EXPORTS
  // ==================================================

  function csvCell(value) {
    const str = String(value ?? "");
    if (/[",\n\r]/.test(str)) {
      return `"${str.replace(/"/g, '""')}"`;
    }
    return str;
  }

  function exportCsv() {
    const headers = [
      "id",
      "name",
      "category",
      "rating",
      "comment",
      "date",
      "status",
      "Priority",
      "Sentiment",
      "Needs Attention",
    ];
    const rows = state.records.map((r) => [
      r.id || "",
      r.name || "",
      r.category || "",
      r.rating ?? "",
      r.comment || "",
      r.date || "",
      r.status || "New",
      getPriority(r.rating),
      getSentiment(r.rating),
      r.needs_attention === true ? "True" : "False",
    ]);

    const csv =
      "\uFEFF" +
      [headers, ...rows].map((row) => row.map(csvCell).join(",")).join("\r\n");

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    triggerDownload(blob, "customer_feedback.csv");
    showToast("Exported customer_feedback.csv");
  }

  function exportJson() {
    const json = JSON.stringify(state.records, null, 4);
    const blob = new Blob([json], { type: "application/json;charset=utf-8;" });
    triggerDownload(blob, "feedback.json");
    showToast("Exported feedback.json");
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  // ==================================================
  // NAVIGATION & EVENTS
  // ==================================================

  function closeSidebar() {
    document.getElementById("sidebar").classList.remove("open");
    document.getElementById("mobile-backdrop").classList.remove("visible");
  }

  function switchPage(pageId) {
    if (!PAGE_TITLES[pageId]) return;
    state.currentPage = pageId;

    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.page === pageId);
    });

    document.querySelectorAll(".page").forEach((sec) => {
      sec.classList.toggle("active", sec.id === `page-${pageId}`);
    });

    document.getElementById("topbar-title").textContent = PAGE_TITLES[pageId];
    closeSidebar();
    renderCurrentPage();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function bindEvents() {
    document.getElementById("nav-list").addEventListener("click", (e) => {
      const btn = e.target.closest(".nav-item");
      if (btn) switchPage(btn.dataset.page);
    });

    document.body.addEventListener("click", (e) => {
      const gotoBtn = e.target.closest("[data-goto]");
      if (gotoBtn) switchPage(gotoBtn.dataset.goto);
    });

    document.getElementById("topbar-submit-btn").addEventListener("click", () => {
      switchPage("submit");
    });
    document.getElementById("topbar-export-btn").addEventListener("click", exportCsv);
    document.getElementById("download-csv-btn").addEventListener("click", exportCsv);
    document.getElementById("download-json-btn").addEventListener("click", exportJson);

    document.getElementById("open-sidebar-btn").addEventListener("click", () => {
      document.getElementById("sidebar").classList.add("open");
      document.getElementById("mobile-backdrop").classList.add("visible");
    });
    document.getElementById("close-sidebar-btn").addEventListener("click", closeSidebar);
    document.getElementById("mobile-backdrop").addEventListener("click", closeSidebar);

    // Rating pills
    document.getElementById("rating-picker").addEventListener("click", (e) => {
      const pill = e.target.closest(".rate-pill");
      if (!pill) return;
      state.selectedRating = Number(pill.dataset.rating);
      document.querySelectorAll(".rate-pill").forEach((p) => {
        p.classList.toggle("active", p === pill);
      });
    });

    // Character counter
    const commentInput = document.getElementById("input-comment");
    const charCount = document.getElementById("comment-char-count");
    commentInput.addEventListener("input", () => {
      charCount.textContent = `${commentInput.value.length} / 2000`;
    });

    // Submit form
    document.getElementById("feedback-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const msgEl = document.getElementById("form-feedback-msg");
      const name = document.getElementById("input-name").value.trim();
      const category = document.getElementById("input-category").value;
      const comment = commentInput.value.trim();

      const showFormMsg = (text, isError) => {
        msgEl.hidden = false;
        msgEl.className = `inline-alert ${isError ? "error" : "success"}`;
        msgEl.textContent = text;
      };

      if (!name) {
        showFormMsg("Please enter your name.", true);
        return;
      }
      if (!comment) {
        showFormMsg("Please write a short comment before submitting.", true);
        return;
      }

      const newRecord = {
        id: getNextFeedbackId(state.records),
        name,
        category,
        rating: state.selectedRating,
        comment,
        date: todayIso(),
        status: "New",
        needs_attention: false,
      };

      saveRecords([...state.records, newRecord]);
      state.selectedRecordId = newRecord.id;
      document.getElementById("feedback-form").reset();
      state.selectedRating = 5;
      document.querySelectorAll(".rate-pill").forEach((p) => {
        p.classList.toggle("active", p.dataset.rating === "5");
      });
      charCount.textContent = "0 / 2000";
      showFormMsg(
        `Thank you! Your feedback was saved with ID ${newRecord.id}.`,
        false
      );
      showToast(`Feedback ${newRecord.id} saved!`);
    });

    // Management filters & table click
    [
      "filter-search",
      "filter-rating",
      "filter-category",
      "filter-status",
      "filter-priority",
      "filter-attention",
      "filter-sort",
    ].forEach((id) => {
      const el = document.getElementById(id);
      const evt = id === "filter-search" ? "input" : "change";
      el.addEventListener(evt, renderManagePage);
    });

    document.getElementById("clear-filters-btn").addEventListener("click", () => {
      document.getElementById("filter-search").value = "";
      document.getElementById("filter-rating").value = "All";
      document.getElementById("filter-category").value = "All";
      document.getElementById("filter-status").value = "All";
      document.getElementById("filter-priority").value = "All";
      document.getElementById("filter-attention").value = "All";
      document.getElementById("filter-sort").value = "newest";
      renderManagePage();
    });

    document.getElementById("manage-table-container").addEventListener("click", (e) => {
      const row = e.target.closest("tr[data-record-id]");
      if (!row) return;
      state.selectedRecordId = row.dataset.recordId;
      renderManagePage();
    });

    document.getElementById("inspector-select-id").addEventListener("change", (e) => {
      state.selectedRecordId = e.target.value;
      renderManagePage();
    });

    // Priority filter tabs
    document.getElementById("priority-tabs").addEventListener("click", (e) => {
      const tab = e.target.closest(".tab-pill");
      if (!tab) return;
      state.priorityFilter = tab.dataset.priority;
      document.querySelectorAll(".tab-pill").forEach((t) => {
        t.classList.toggle("active", t === tab);
      });
      renderPriorityPage();
    });

    // Reset demo data
    document.getElementById("reset-demo-btn").addEventListener("click", async () => {
      try {
        localStorage.removeItem(STORAGE_KEY);
        const seed = await fetchSeedRecords();
        saveRecords(seed);
        state.selectedRecordId = seed[0]?.id ?? null;
        renderAll();
        showToast("Demo data restored from feedback.json.");
      } catch {
        showToast("Failed to reload feedback.json.", true);
      }
    });
  }

  // ==================================================
  // INIT
  // ==================================================

  async function init() {
    bindEvents();
    await loadInitialRecords();
    renderAll();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
