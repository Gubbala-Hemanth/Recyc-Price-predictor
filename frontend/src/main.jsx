import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import "./styles.css";

const materials = ["Iron", "Steel", "Plastic", "Paper", "Aluminium", "Copper", "Cardboard"];
const api = import.meta.env.VITE_API_URL || "http://localhost:8000";
const newItem = () => ({ material: "Copper", weight_kg: 10, observation_date: "2026-09-06" });
const MaterialName = ({ children }) => <span style={{fontWeight: 800, color: "#126947", background: "#d9f0df", padding: "4px 8px", borderRadius: "6px"}}>{children}</span>;

function AnalyticsPanel({ analytics, chartData }) {
  const models = analytics?.metrics?.models ? Object.entries(analytics.metrics.models) : [];
  const importance = analytics?.permutation_importance || [];
  return <section className="panel"><p className="eyebrow">MODEL ANALYTICS</p><h2>Evidence behind the estimate</h2><div className="cards"><article><small>CONSOLIDATED RECORDS</small><strong>231</strong></article><article><small>TRAINING TARGET ROWS</small><strong>{analytics?.metrics?.dataset?.rows || 11}</strong></article><article><small>CV FOLDS</small><strong>{analytics?.metrics?.cross_validation?.folds || 5}</strong></article></div><h3>Model comparison</h3><div className="table">{models.map(([name, values]) => <div className="row" key={name}><b>{name.replaceAll("_", " ")}</b><span>RMSE: {Number(values.RMSE).toFixed(2)}</span><span>R²: {Number(values.R2).toFixed(3)}</span></div>)}</div><h3>Permutation importance</h3><div className="table">{importance.map((item) => <div className="row" key={item.feature}><b>{item.feature}</b><span>{Number(item.importance_mean).toFixed(4)}</span></div>)}</div><ResponsiveContainer width="100%" height={260}><BarChart data={chartData}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="material" /><YAxis /><Tooltip /><Bar dataKey="value" fill="#1e9b70" /></BarChart></ResponsiveContainer><div className="note">Metrics are calculated from the supplied public data. Because the SScrap training subset is small, use them as educational evidence rather than a guarantee of market accuracy.</div></section>;
}

function App() {
  const [items, setItems] = useState([newItem()]);
  const [batchResult, setBatchResult] = useState(null);
  const [error, setError] = useState("");
  const [history, setHistory] = useState(() => JSON.parse(localStorage.getItem("recycprice-history") || "[]"));
  const [page, setPage] = useState("home");
  const [loading, setLoading] = useState(false);
  const [analytics, setAnalytics] = useState(null);
  useEffect(() => { if (page === "analytics" && !analytics) fetch(`${api}/analytics`).then(response => response.json()).then(setAnalytics).catch(() => setError("Analytics data is unavailable")); }, [page, analytics]);
  const updateItem = (index, field, value) => setItems(items.map((item, i) => field === "observation_date" && index === 0 ? {...item, observation_date: value} : i === index ? {...item, [field]: value} : item));
  const addItem = () => setItems([...items, {...newItem(), observation_date: items[0].observation_date}]);
  const removeItem = (index) => setItems(items.length === 1 ? items : items.filter((_, i) => i !== index));

  async function predict(event) {
    event.preventDefault(); setLoading(true); setError("");
    try {
      const response = await fetch(`${api}/predict/batch`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({items: items.map(item => ({...item, weight_kg: Number(item.weight_kg)}))}) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Batch prediction failed");
      setBatchResult(data); const next = [...data.items, ...history].slice(0, 50); setHistory(next); localStorage.setItem("recycprice-history", JSON.stringify(next)); setPage("results");
    } catch (e) { setError(e.message); } finally { setLoading(false); }
  }

  const chartData = materials.map((material) => ({ material, value: history.find(x => x.material === material)?.predicted_price_per_kg_inr || 0 }));
  return <div className="app"><header><div className="brand">♻ RecycPrice <span>AI</span></div></header><aside className="sidebar"><nav>{[["home","Home"],["predict","Predict"],["results","Results"],["analytics","Analytics"],["history","History"]].map(([id,label]) => <button className={page === id ? "active" : ""} onClick={() => setPage(id)} key={id}>{label}</button>)}</nav></aside>
    <main>{page === "home" && <section className="hero"><p className="eyebrow">MACHINE LEARNING · CIRCULAR ECONOMY</p><h1>Know the value of your recyclable materials.</h1><p className="lead">Estimate multiple recyclable materials together and see the combined selling value.</p><button className="primary" onClick={() => setPage("predict")}>Analyze materials →</button><div className="cards"><article><b>7</b><small>material categories</small></article><article><b>11</b><small>verified SScrap records</small></article><article><b>2</b><small>public data sources</small></article></div><div className="note">Estimates are based on verified Delhi NCR pickup-rate records. They are not guaranteed market quotes.</div></section>}
    {page === "predict" && <section className="panel"><p className="eyebrow">BATCH PRICE ESTIMATOR</p><h2>Analyze multiple items</h2><form onSubmit={predict}>{items.map((item, index) => <div className="item-row" key={index}><div className="item-heading">Item {index + 1}{items.length > 1 && <button type="button" className="remove" onClick={() => removeItem(index)}>Remove</button>}</div><label>Material<select value={item.material} onChange={e => updateItem(index, "material", e.target.value)}>{materials.map(m => <option key={m}>{m}</option>)}</select></label><label>Weight (kg)<input type="number" min="1" step="1" value={item.weight_kg} onChange={e => updateItem(index, "weight_kg", e.target.value)} required /></label>{index === 0 ? <label>Observation date<input type="date" value={item.observation_date} onChange={e => updateItem(index, "observation_date", e.target.value)} /></label> : <div className="same-date">Observation date: {items[0].observation_date} (same as Item 1)</div>}</div>)}<div className="actions"><button type="button" className="secondary" onClick={addItem}>+ Add another item</button><button className="primary" disabled={loading}>{loading ? "Analyzing…" : "Analyze all items"}</button></div></form>{error && <p className="error">{error}</p>}</section>}
    {page === "results" && <section className="panel results-panel"><p className="eyebrow">ANALYSIS RESULTS</p>{!batchResult ? <><h2>No results yet</h2><p className="muted">Analyze one or more items first to view the results here.</p><button className="primary" onClick={() => setPage("predict")}>Go to prediction</button></> : <><div className="result"><div><small>ITEMS ANALYZED</small><strong>{batchResult.items.length}</strong></div><div><small>COMBINED VALUE</small><strong>₹{batchResult.total_estimated_value_inr.toFixed(2)}</strong></div>{batchResult.items.map((item, i) => <p key={i}><MaterialName>{item.material}</MaterialName> · {item.weight_kg} kg = ₹{item.estimated_total_value_inr.toFixed(2)} (₹{item.predicted_price_per_kg_inr.toFixed(2)}/kg)</p>)}</div><button className="primary" onClick={() => setPage("predict")}>Analyze again</button></>}</section>}
    {page === "analytics" && <AnalyticsPanel analytics={analytics} chartData={chartData} />}
    {page === "history" && <section className="panel"><p className="eyebrow">PREDICTION HISTORY</p><h2>Recent estimates</h2>{history.length === 0 ? <p className="muted">No predictions yet.</p> : <div className="table">{history.map((item, i) => <div className="row" key={i}><span><MaterialName>{item.material}</MaterialName> · {item.weight_kg} kg</span><b>₹{item.estimated_total_value_inr.toFixed(2)}</b></div>)}</div>}</section>}</main><footer>RecycPrice AI · Educational project · Estimates are not financial advice</footer></div>
}
createRoot(document.getElementById("root")).render(<App />);
