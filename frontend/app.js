const state = { data: null, meta: null };
const color = {
  primary: "#6c63ff",
  secondary: "#00bfa6",
  danger: "#ff5c75",
  warning: "#ffb547",
};

const elements = {
  startDate: document.getElementById("start-date"),
  endDate: document.getElementById("end-date"),
  countries: document.getElementById("countries"),
  clusters: document.getElementById("clusters"),
  forecastMonths: document.getElementById("forecast-months"),
  status: document.getElementById("status"),
};

function formatCurrency(value) {
  return `£${Number(value || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}`;
}

function formatNumber(value) {
  return Number(value || 0).toLocaleString();
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(body.detail || "Request failed");
  }
  return response.json();
}

async function loadMeta() {
  state.meta = await fetchJson("/api/meta");
  elements.startDate.min = state.meta.min_date;
  elements.startDate.max = state.meta.max_date;
  elements.endDate.min = state.meta.min_date;
  elements.endDate.max = state.meta.max_date;
  elements.startDate.value = state.meta.min_date;
  elements.endDate.value = state.meta.max_date;
  elements.countries.innerHTML = state.meta.countries
    .map((country) => `<option value="${country}" ${country === "United Kingdom" ? "selected" : ""}>${country}</option>`)
    .join("");
}

function selectedCountries() {
  return Array.from(elements.countries.selectedOptions).map((option) => option.value);
}

async function loadDashboard() {
  elements.status.textContent = "Updating...";
  const params = new URLSearchParams({
    start_date: elements.startDate.value,
    end_date: elements.endDate.value,
    clusters: elements.clusters.value,
    forecast_months: elements.forecastMonths.value,
  });
  selectedCountries().forEach((country) => params.append("countries", country));
  try {
    state.data = await fetchJson(`/api/dashboard?${params}`);
    renderDashboard();
    elements.status.textContent = "Live";
  } catch (error) {
    elements.status.textContent = "Error";
    document.getElementById("insights").innerHTML =
      `<div class="error">${error.message}</div>`;
  }
}

function renderKpis() {
  const kpis = state.data.kpis;
  const items = [
    ["Total revenue", formatCurrency(kpis.revenue)],
    ["Orders", formatNumber(kpis.orders)],
    ["Customers", formatNumber(kpis.customers)],
    ["Average order", formatCurrency(kpis.average_order)],
  ];
  document.getElementById("kpis").innerHTML = items
    .map(([label, value]) => `<article class="kpi"><div class="kpi-label">${label}</div><div class="kpi-value">${value}</div></article>`)
    .join("");
}

function renderInsights() {
  document.getElementById("insights").innerHTML = state.data.insights
    .map((insight) => `<div class="insight"><strong>AI Insight:</strong> ${insight}</div>`)
    .join("");
}

function plot(container, data, layout) {
  Plotly.react(container, data, {
    template: "plotly_white",
    font: { family: "Inter, Arial", color: "#1e293b" },
    margin: { l: 50, r: 25, t: 55, b: 45 },
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    ...layout,
  }, { responsive: true, displaylogo: false });
}

function renderDashboard() {
  renderKpis();
  renderInsights();
  const d = state.data;

  plot("daily-chart", [{
    x: d.daily_sales.map((row) => row.Date),
    y: d.daily_sales.map((row) => row.Sales),
    type: "scatter", mode: "lines", line: { color: color.primary, width: 3 },
  }], { title: "Daily revenue trend", yaxis: { title: "Revenue (£)" } });

  plot("country-chart", [{
    x: d.country_sales.map((row) => row.Country),
    y: d.country_sales.map((row) => row.Revenue),
    type: "bar", marker: { color: color.secondary },
  }], { title: "Revenue by country", yaxis: { title: "Revenue (£)" } });

  plot("monthly-chart", [{
    x: d.monthly_sales.map((row) => row.YearMonth),
    y: d.monthly_sales.map((row) => row.Sales),
    type: "bar", marker: { color: color.secondary },
  }], { title: "Monthly revenue", yaxis: { title: "Revenue (£)" } });

  plot("heatmap-chart", [{
    z: d.hourly_heatmap.z,
    x: d.hourly_heatmap.x,
    y: d.hourly_heatmap.y,
    type: "heatmap", colorscale: "Purples",
  }], { title: "Revenue by day and hour", xaxis: { title: "Hour" }, yaxis: { title: "Day" } });

  plot("product-chart", [{
    y: d.top_products.map((row) => row.Description),
    x: d.top_products.map((row) => row.Revenue),
    type: "bar", orientation: "h", marker: { color: color.primary },
  }], { title: "Top products by revenue", xaxis: { title: "Revenue (£)" } });

  plot("segment-chart", [{
    x: d.customer_segments.map((row) => row.Recency),
    y: d.customer_segments.map((row) => row.Monetary),
    text: d.customer_segments.map((row) => row.Segment),
    type: "scatter", mode: "markers",
    marker: {
      size: d.customer_segments.map((row) => Math.max(8, Math.min(30, row.Frequency))),
      color: d.customer_segments.map((row) => row.Cluster),
      colorscale: "Viridis",
    },
  }], {
    title: "RFM customer segments",
    xaxis: { title: "Days since last purchase" },
    yaxis: { title: "Customer revenue (£)" },
  });

  const forecastActual = d.forecast.filter((row) => row.Type === "Actual");
  const forecastFuture = d.forecast.filter((row) => row.Type === "Forecast");
  plot("forecast-chart", [
    { x: forecastActual.map((row) => row.YearMonth), y: forecastActual.map((row) => row.Sales), type: "scatter", mode: "lines+markers", name: "Actual", line: { color: color.primary } },
    { x: forecastFuture.map((row) => row.YearMonth), y: forecastFuture.map((row) => row.Sales), type: "scatter", mode: "lines+markers", name: "Forecast", line: { color: color.danger } },
  ], { title: "Monthly sales forecast", yaxis: { title: "Revenue (£)" } });

  renderTable("product-table", d.top_products, [
    ["Description", "Product"], ["Revenue", "Revenue (£)", formatCurrency], ["Quantity", "Quantity", formatNumber],
  ]);
  renderTable("segment-table", d.segment_summary, [
    ["Segment", "Segment"], ["Customers", "Customers", formatNumber],
    ["AvgRevenue", "Average revenue", formatCurrency], ["AvgFrequency", "Average frequency", (value) => Number(value).toFixed(1)],
  ]);
  renderTable("model-table", d.model, [["Metric", "Metric"], ["Value", "Value", (value) => Number(value).toFixed(4)]]);
  renderTable("quality-table", d.quality, [["Check", "Check"], ["Result", "Result", formatNumber]]);
}

function renderTable(containerId, rows, columns) {
  if (!rows.length) {
    document.getElementById(containerId).innerHTML = "<p>No data available.</p>";
    return;
  }
  const head = columns.map(([, label]) => `<th>${label}</th>`).join("");
  const body = rows.map((row) =>
    `<tr>${columns.map(([key, , formatter]) => `<td>${formatter ? formatter(row[key]) : row[key]}</td>`).join("")}</tr>`
  ).join("");
  document.getElementById(containerId).innerHTML = `<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`;
}

document.querySelectorAll(".nav-button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".nav-button").forEach((item) => item.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((panel) => panel.classList.remove("active"));
    button.classList.add("active");
    document.getElementById(button.dataset.tab).classList.add("active");
  });
});

elements.clusters.addEventListener("input", () => {
  document.getElementById("clusters-value").textContent = elements.clusters.value;
});
elements.forecastMonths.addEventListener("input", () => {
  document.getElementById("forecast-value").textContent = elements.forecastMonths.value;
});
document.getElementById("apply-filters").addEventListener("click", loadDashboard);

(async () => {
  try {
    await loadMeta();
    await loadDashboard();
  } catch (error) {
    elements.status.textContent = "Error";
    document.getElementById("insights").innerHTML =
      `<div class="error">Unable to initialize the dashboard: ${error.message}</div>`;
  }
})();
