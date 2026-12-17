import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Chart, ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from "chart.js";
import { Doughnut, Bar } from "react-chartjs-2";
import "./style.css";
Chart.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

const FIELDS = { cgpa: ["CGPA", 5, 10, 0.1, 7.5], dsa_solved: ["DSA problems solved", 0, 600, 10, 200],
  aptitude: ["Aptitude score", 20, 100, 1, 60], mock_interview: ["Mock interview (out of 10)", 0, 10, 0.5, 5],
  projects: ["Projects", 0, 5, 1, 2], attendance: ["Attendance %", 40, 100, 1, 75], communication: ["Communication (out of 10)", 1, 10, 0.5, 6] };
const COLORS = { ready: "#1f8a5b", "at-risk": "#d99a1c", unprepared: "#c4453c" };
const bars = (g) => ({ labels: Object.keys(g).map((k) => FIELDS[k][0]), datasets: [{ label: "Gap to ready median (%)", data: Object.values(g), backgroundColor: "#3b4cca" }] });

async function api(path, body) {
  const res = await fetch(path, body && { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!res.ok) throw new Error(res.status);
  return res.json();
}

function App() {
  const [cohort, setCohort] = useState();
  const [form, setForm] = useState(Object.fromEntries(Object.entries(FIELDS).map(([k, f]) => [k, f[4]])));
  const [result, setResult] = useState();
  const [error, setError] = useState("");
  const fail = () => setError("Can't reach the API. Start the backend and reload.");
  useEffect(() => { api("/api/cohort").then(setCohort).catch(fail); }, []);
  const check = () => api("/api/predict", form).then(setResult).catch(fail);
  return (
    <main>
      <h1>Vigilo</h1>
      <p>Placement readiness, and what to fix first. Demo data is synthetic.</p>
      {error && <p role="alert">{error}</p>}
      {cohort && <section>
        <div><h2>Batch of 200</h2><Doughnut data={{ labels: Object.keys(cohort.tiers), datasets: [{ data: Object.values(cohort.tiers), backgroundColor: Object.keys(cohort.tiers).map((t) => COLORS[t]) }] }} /></div>
        <div><h2>Average skill gaps</h2><Bar data={bars(cohort.gaps)} options={{ indexAxis: "y" }} />
          <small>{cohort.metrics.model.replace("_", " ")}: {(cohort.metrics.test_accuracy * 100).toFixed(1)}% test accuracy on synthetic data</small></div>
      </section>}
      <section>
        <div><h2>Check a student</h2>
          {Object.entries(FIELDS).map(([k, [label, min, max, step]]) => <label key={k}>{label}: <b>{form[k]}</b>
            <input type="range" min={min} max={max} step={step} value={form[k]} onChange={(e) => { setForm({ ...form, [k]: Number(e.target.value) }); setResult(); }} /></label>)}
          <button onClick={check}>Check readiness</button></div>
        <div>{result ? <>
          <h2 style={{ color: COLORS[result.tier] }}>{result.tier}</h2>
          <p>{Object.entries(result.probabilities).map(([t, p]) => `${t} ${Math.round(p * 100)}%`).join(", ")}</p>
          <Bar data={bars(result.gaps)} options={{ indexAxis: "y" }} />
          <h3>Do next</h3><ol>{result.actions.map((a) => <li key={a}>{a}</li>)}</ol>
        </> : <p>Set the sliders, then check readiness.</p>}</div>
      </section>
    </main>
  );
}
createRoot(document.getElementById("root")).render(<App />);
