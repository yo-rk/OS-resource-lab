import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  BookOpen,
  Check,
  ChevronRight,
  Download,
  FlaskConical,
  FolderOpen,
  Home,
  Info,
  Menu,
  Pause,
  Play,
  RotateCcw,
  Save,
  SkipBack,
  SkipForward,
  Upload,
  X,
} from "lucide-react";
import {
  algorithms,
  copy,
  explanations,
  modules,
  notes,
  presets,
  type Data,
  type Module,
} from "./data";
import { Editor, RequestEditor } from "./Editors";
import { fmt, Table, Visual } from "./Visuals";
import "./style.css";

type Saved = {
  version: 1;
  name: string;
  module: Module;
  algorithm: string;
  data: Data;
};
const storageKey = "os-resource-lab.scenarios.v1";
function download(name: string, text: string, type: string) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function csv(rows: Data[]) {
  if (!rows.length) return "";
  const keys = Object.keys(rows[0]);
  const esc = (v: any) => '"' + fmt(v).replaceAll('"', '""') + '"';
  return [
    keys.map(esc).join(","),
    ...rows.map((r) => keys.map((k) => esc(r[k])).join(",")),
  ].join("\r\n");
}
async function api(path: string, payload: any) {
  const response = await fetch("/api/" + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const body = await response.json();
  if (!response.ok)
    throw new Error(
      typeof body.detail === "string"
        ? body.detail
        : "Invalid input. Check all fields and matrix dimensions.",
    );
  return body;
}
function App() {
  const [page, setPage] = useState<Module | "home">("home");
  const [data, setData] = useState<Data>(copy(presets.cpu[0].data));
  const [algorithm, setAlgorithm] = useState("FCFS"),
    [preset, setPreset] = useState(0),
    [epoch, setEpoch] = useState(0);
  const [result, setResult] = useState<Data | null>(null),
    [index, setIndex] = useState(0),
    [playing, setPlaying] = useState(false),
    [speed, setSpeed] = useState(1);
  const [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [tab, setTab] = useState("visual");
  const [saved, setSaved] = useState<Saved[]>([]),
    [scenarioName, setScenarioName] = useState("My experiment"),
    [mobile, setMobile] = useState(false),
    [health, setHealth] = useState("Checking engine");
  const generation = useRef(0),
    upload = useRef<HTMLInputElement>(null);
  useEffect(() => {
    fetch("/api/health")
      .then((r) => {
        if (!r.ok) throw Error();
        setHealth("Engine connected");
      })
      .catch(() => setHealth("Engine unavailable"));
    try {
      const value = JSON.parse(localStorage.getItem(storageKey) || "[]");
      if (Array.isArray(value))
        setSaved(
          value
            .filter(
              (x) =>
                x?.version === 1 &&
                modules.some((m) => m.id === x.module) &&
                typeof x.name === "string" &&
                typeof x.algorithm === "string" &&
                x.data &&
                typeof x.data === "object",
            )
            .slice(0, 30),
        );
    } catch {
      setNotice(
        "Saved scenarios could not be read. You can still run simulations.",
      );
    }
  }, []);
  useEffect(() => {
    if (!playing || !result) return;
    const timer = setInterval(
      () =>
        setIndex((i) => {
          if (i >= result.trace.length - 1) {
            setPlaying(false);
            return i;
          }
          return i + 1;
        }),
      1000 / speed,
    );
    return () => clearInterval(timer);
  }, [playing, result, speed]);
  function invalidate() {
    generation.current++;
    setResult(null);
    setPlaying(false);
    setIndex(0);
    setError("");
    setNotice("");
    setBusy(false);
  }
  function open(module: Module, p = 0) {
    window.scrollTo({ top: 0, behavior: "instant" });
    invalidate();
    setPage(module);
    setPreset(p);
    setData(copy(presets[module][p].data));
    setAlgorithm(algorithms[module][0]);
    setEpoch((e) => e + 1);
    setTab("visual");
    setMobile(false);
  }
  function change(next: Data) {
    invalidate();
    setData(next);
  }
  function reset() {
    if (page === "home") return;
    invalidate();
    setData(copy(presets[page][preset].data));
    setEpoch((e) => e + 1);
  }
  async function run(request?: Data) {
    if (page === "home") return;
    const ticket = ++generation.current;
    setPlaying(false);
    setBusy(true);
    setError("");
    setNotice("");
    setResult(null);
    try {
      const value = await api("simulate", {
        module: page,
        algorithm,
        data: request ? { ...data, request } : data,
      });
      if (ticket === generation.current) {
        setResult(value);
        setIndex(0);
        setTab("visual");
      }
    } catch (e) {
      if (ticket === generation.current) setError((e as Error).message);
    } finally {
      if (ticket === generation.current) setBusy(false);
    }
  }
  function store(value: Saved[]) {
    try {
      localStorage.setItem(storageKey, JSON.stringify(value));
      setSaved(value);
      return true;
    } catch {
      setError(
        "Browser storage is unavailable or full. Export your scenario as JSON instead.",
      );
      return false;
    }
  }
  async function save() {
    if (page === "home") return;
    try {
      await api("validate", { module: page, algorithm, data });
      if (!scenarioName.trim()) throw Error("Enter a scenario name.");
      const entry: Saved = {
        version: 1,
        name: scenarioName.trim().slice(0, 80),
        module: page,
        algorithm,
        data: copy(data),
      };
      const next = [
        entry,
        ...saved.filter(
          (s) => s.name !== entry.name || s.module !== entry.module,
        ),
      ].slice(0, 30);
      if (store(next)) setNotice("Scenario saved in this browser.");
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function load(s: any) {
    const ticket = ++generation.current;
    setPlaying(false);
    setBusy(false);
    try {
      if (
        s.version !== 1 ||
        typeof s.name !== "string" ||
        s.name.length > 80 ||
        !modules.some((m) => m.id === s.module)
      )
        throw Error("Expected a version 1 OS Resource Lab scenario.");
      await api("validate", {
        module: s.module,
        algorithm: s.algorithm,
        data: s.data,
      });
      if (ticket !== generation.current) return;
      open(s.module);
      setData(copy(s.data));
      setAlgorithm(s.algorithm);
      setScenarioName(s.name);
      setNotice("Scenario loaded. Run simulation to see results.");
    } catch (e) {
      if (ticket === generation.current) setError((e as Error).message);
    }
  }
  async function importFile(file: File) {
    if (file.size > 100000) {
      setError("Scenario files must be smaller than 100 KB.");
      return;
    }
    try {
      await load(JSON.parse(await file.text()));
    } catch {
      setError("This file is not valid JSON.");
    }
  }
  const current = modules.find((m) => m.id === page),
    module = page === "home" ? "cpu" : page;
  const rows = result
    ? result.trace.map((s: any, i: number) => ({ step: i + 1, ...s }))
    : [];
  return (
    <div className="app">
      <aside className={"sidebar " + (mobile ? "open" : "")}>
        <a
          className="brand"
          href="#"
          onClick={(e) => {
            e.preventDefault();
            window.scrollTo({ top: 0, behavior: "instant" });
            invalidate();
            setPage("home");
            setMobile(false);
          }}
        >
          <div className="brand-icon">
            <FlaskConical size={23} />
          </div>
          <div>
            OS Resource Lab<span>OPERATING SYSTEMS, EXPLAINED</span>
          </div>
        </a>
        <div className="nav-caption">WORKSPACE</div>
        <button
          className={"nav-item " + (page === "home" ? "selected" : "")}
          onClick={() => {
            window.scrollTo({ top: 0, behavior: "instant" });
            invalidate();
            setPage("home");
            setMobile(false);
          }}
        >
          <Home size={19} />
          Overview
        </button>
        <div className="nav-caption labs-caption">SIMULATION LABS</div>
        <nav>
          {modules.map((m) => (
            <button
              key={m.id}
              className={"nav-item " + (page === m.id ? "selected" : "")}
              onClick={() => open(m.id)}
            >
              <m.icon size={19} />
              {m.name}
              {page === m.id && <span className="nav-marker" />}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="local-tag">
            <span />
            {health}
          </div>
          <p>
            Simulated systems.
            <br />
            Real understanding.
          </p>
          <span className="version">OS Resource Lab · v1.0</span>
        </div>
      </aside>
      {mobile && (
        <button
          className="scrim"
          aria-label="Close navigation"
          onClick={() => setMobile(false)}
        />
      )}
      <main>
        <header className="topbar">
          <div className="breadcrumb">
            <button
              className="icon-button mobile-menu"
              aria-label="Open navigation"
              onClick={() => setMobile(true)}
            >
              <Menu size={20} />
            </button>
            <span>Workspace</span>
            <ChevronRight size={14} />
            <b>{current?.name ?? "Overview"}</b>
          </div>
          <span className="simulation-label">
            <Activity size={14} />
            Interactive simulation
          </span>
        </header>
        <div className="content">
          {error && (
            <div role="alert" className="alert error">
              <Info size={18} />
              {error}
              <button aria-label="Dismiss error" onClick={() => setError("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {notice && (
            <div role="status" className="alert notice">
              <Check size={18} />
              {notice}
              <button aria-label="Dismiss notice" onClick={() => setNotice("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {page === "home" ? (
            <>
              <section className="welcome">
                <div>
                  <div className="eyebrow">
                    YOUR OPERATING SYSTEMS WORKBENCH
                  </div>
                  <h1>
                    Make the invisible
                    <br />
                    <span>understandable.</span>
                  </h1>
                  <p>
                    Explore the decisions behind every running system.
                    <br />
                    Build a workload, step through it, and see the trade-offs.
                  </p>
                  <button className="primary" onClick={() => open("cpu")}>
                    <Play size={16} />
                    Start an experiment
                  </button>
                </div>
                <div className="hero-graphic" aria-hidden="true">
                  <div className="graphic-top">
                    <span>CPU / EXECUTION TRACE</span>
                    <span className="graphic-dot" />
                  </div>
                  <div className="graphic-queue">
                    <span>P1</span>
                    <span>P2</span>
                    <span>P3</span>
                    <span>P4</span>
                  </div>
                  <div className="graphic-timeline">
                    <i />
                    <i />
                    <i />
                    <i />
                  </div>
                  <div className="graphic-ticks">
                    <span>0</span>
                    <span>4</span>
                    <span>8</span>
                    <span>12</span>
                    <span>16</span>
                  </div>
                  <div className="graphic-bottom">
                    <span>INPUT</span>
                    <div />
                    <span>DECISION</span>
                    <div />
                    <span>INSIGHT</span>
                  </div>
                </div>
              </section>
              <div className="section-heading">
                <div>
                  <h2>Choose your lab</h2>
                  <p>Five perspectives on how an operating system works.</p>
                </div>
                <span className="outline-pill">
                  Deterministic · Step by step
                </span>
              </div>
              <div className="lab-grid">
                {modules.map((m) => (
                  <button
                    className="lab-card"
                    key={m.id}
                    onClick={() => open(m.id)}
                  >
                    <div className="card-top">
                      <span
                        className="module-icon"
                        style={{ color: m.color, background: m.color + "12" }}
                      >
                        <m.icon size={24} />
                      </span>
                      <span className="card-tag">{m.tag}</span>
                    </div>
                    <h3>{m.name}</h3>
                    <p>{m.description}</p>
                    <span className="card-link">
                      Open lab
                      <ChevronRight size={16} />
                    </span>
                  </button>
                ))}
                <div className="guide-card">
                  <BookOpen size={24} />
                  <h3>Learn by changing one thing.</h3>
                  <p>
                    Start with a preset. Change a quantum, a frame count, or a
                    request. Compare the outcome.
                  </p>
                  <span>Every result has a trace.</span>
                </div>
              </div>
              <section className="preset-section">
                <div className="section-heading">
                  <div>
                    <h2>A good place to start</h2>
                    <p>
                      Small experiments with something interesting to discover.
                    </p>
                  </div>
                </div>
                <div className="preset-cards">
                  <button onClick={() => open("pages", 0)}>
                    <span className="preset-symbol">↺</span>
                    <div>
                      <b>When more memory makes it worse</b>
                      <span>Explore Belady’s anomaly with FIFO</span>
                    </div>
                    <ChevronRight size={18} />
                  </button>
                  <button onClick={() => open("banker", 1)}>
                    <ShieldIcon />
                    <div>
                      <b>Can every process finish?</b>
                      <span>Investigate a system with no safe sequence</span>
                    </div>
                    <ChevronRight size={18} />
                  </button>
                </div>
              </section>
            </>
          ) : (
            <>
              <div className="page-heading">
                <div>
                  <div className="eyebrow">
                    SIMULATION LAB / {current?.short.toUpperCase()}
                  </div>
                  <h1>{current?.name}</h1>
                  <p>{current?.description}</p>
                </div>
                <button onClick={reset}>
                  <RotateCcw size={16} />
                  Reset inputs
                </button>
              </div>
              <div className="workspace-grid">
                <section className="panel input-panel">
                  <div className="panel-heading">
                    <h2>Workload</h2>
                    <span className="outline-pill">Editable</span>
                  </div>
                  <label className="field">
                    <span>Example scenario</span>
                    <select
                      aria-label="Example scenario"
                      value={preset}
                      onChange={(e) => open(module, Number(e.target.value))}
                    >
                      {presets[module].map((p, i) => (
                        <option key={p.name} value={i}>
                          {p.name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <p className="preset-note">{presets[module][preset].note}</p>
                  <label className="field">
                    <span>Algorithm</span>
                    <select
                      aria-label="Algorithm"
                      value={algorithm}
                      onChange={(e) => {
                        invalidate();
                        setAlgorithm(e.target.value);
                      }}
                    >
                      {algorithms[module].map((a) => (
                        <option key={a}>{a}</option>
                      ))}
                    </select>
                  </label>
                  <p className="algorithm-note">{explanations[algorithm]}</p>
                  <div className="divider" />
                  <Editor
                    key={epoch}
                    module={module}
                    data={data}
                    setData={change}
                  />
                  <button
                    className="primary run-button"
                    disabled={busy}
                    onClick={() => run()}
                  >
                    <Play size={17} />
                    {busy ? "Calculating…" : "Run simulation"}
                  </button>
                  {page === "banker" && (
                    <RequestEditor
                      key={`${epoch}-${data.allocation.length}-${data.available.length}`}
                      data={data}
                      onEvaluate={(r) => run(r)}
                      disabled={busy}
                    />
                  )}
                </section>
                <div className="results-column">
                  <section className="panel result-panel">
                    <div className="panel-heading">
                      <h2>Simulation workspace</h2>
                      <span className="outline-pill">
                        {result
                          ? `${result.trace.length} steps`
                          : "Ready when you are"}
                      </span>
                    </div>
                    {result ? (
                      <>
                        <div className="tabs" role="tablist">
                          {["visual", "trace", "compare"].map((t) => (
                            <button
                              key={t}
                              role="tab"
                              aria-selected={tab === t}
                              onClick={() => setTab(t)}
                              className={tab === t ? "active" : ""}
                            >
                              {t === "visual"
                                ? "Visualization"
                                : t === "trace"
                                  ? "Execution trace"
                                  : "Compare algorithms"}
                            </button>
                          ))}
                        </div>
                        {tab === "visual" ? (
                          <>
                            <div className="playback">
                              <div className="button-row">
                                <button
                                  className="icon-button"
                                  aria-label="Previous step"
                                  disabled={index === 0}
                                  onClick={() => {
                                    setPlaying(false);
                                    setIndex((i) => i - 1);
                                  }}
                                >
                                  <SkipBack size={18} />
                                </button>
                                <button
                                  className="play-button"
                                  aria-label={
                                    playing ? "Pause playback" : "Play playback"
                                  }
                                  onClick={() => {
                                    if (
                                      !playing &&
                                      index === result.trace.length - 1
                                    )
                                      setIndex(0);
                                    setPlaying(!playing);
                                  }}
                                >
                                  {playing ? (
                                    <Pause size={17} />
                                  ) : (
                                    <Play size={17} />
                                  )}
                                </button>
                                <button
                                  className="icon-button"
                                  aria-label="Next step"
                                  disabled={index === result.trace.length - 1}
                                  onClick={() => {
                                    setPlaying(false);
                                    setIndex((i) => i + 1);
                                  }}
                                >
                                  <SkipForward size={18} />
                                </button>
                                <button
                                  className="icon-button"
                                  aria-label="Restart playback"
                                  onClick={() => {
                                    setPlaying(false);
                                    setIndex(0);
                                  }}
                                >
                                  <RotateCcw size={16} />
                                </button>
                              </div>
                              <span className="step-count">
                                Step {index + 1} / {result.trace.length}
                              </span>
                              <select
                                aria-label="Playback speed"
                                value={speed}
                                onChange={(e) =>
                                  setSpeed(Number(e.target.value))
                                }
                              >
                                <option value={0.5}>0.5×</option>
                                <option value={1}>1×</option>
                                <option value={2}>2×</option>
                                <option value={4}>4×</option>
                              </select>
                            </div>
                            <input
                              aria-label="Simulation step"
                              className="step-slider"
                              type="range"
                              min={0}
                              max={Math.max(0, result.trace.length - 1)}
                              value={index}
                              onChange={(e) => {
                                setPlaying(false);
                                setIndex(Number(e.target.value));
                              }}
                            />
                            <Visual
                              module={module}
                              result={result}
                              index={index}
                              data={data}
                            />
                            <div className="step-explanation">
                              <Info size={18} />
                              <p>{result.trace[index]?.explanation}</p>
                            </div>
                            {result.decision && (
                              <div className="decision">
                                <b>{result.decision}</b>
                                {result.decision.startsWith("Granted") && (
                                  <button
                                    onClick={() => {
                                      change(copy(result.state));
                                      setEpoch((e) => e + 1);
                                      setNotice(
                                        "Granted allocation applied to the workload.",
                                      );
                                    }}
                                  >
                                    Apply granted state
                                  </button>
                                )}
                              </div>
                            )}
                          </>
                        ) : tab === "trace" ? (
                          <>
                            <p className="muted tiny">
                              Complete deterministic trace. Playback selects a
                              snapshot; this table records the full run.
                            </p>
                            <Table rows={rows} />
                            <button
                              className="export-button"
                              onClick={() =>
                                download(
                                  `${page}-trace.csv`,
                                  csv(rows),
                                  "text/csv",
                                )
                              }
                            >
                              <Download size={16} />
                              Export trace CSV
                            </button>
                          </>
                        ) : (
                          <>
                            <p className="muted tiny">
                              All algorithms run on exactly the same workload.
                              Full-run metrics; timing overhead is excluded.
                            </p>
                            <Table rows={result.comparison} />
                            <button
                              className="export-button"
                              onClick={() =>
                                download(
                                  `${page}-comparison.csv`,
                                  csv(result.comparison),
                                  "text/csv",
                                )
                              }
                            >
                              <Download size={16} />
                              Export comparison CSV
                            </button>
                          </>
                        )}
                      </>
                    ) : (
                      <div className="empty-state">
                        <div className="empty-icon">
                          {current && <current.icon size={34} />}
                        </div>
                        <h3>Your next insight starts here.</h3>
                        <p>
                          Choose a preset or create your own workload.
                          <br />
                          Run the simulation to reveal each decision.
                        </p>
                        <div className="empty-steps">
                          <span>Configure</span>
                          <ChevronRight size={14} />
                          <span>Run</span>
                          <ChevronRight size={14} />
                          <span>Explore</span>
                        </div>
                      </div>
                    )}
                  </section>
                  {result && (
                    <section className="panel">
                      <div className="panel-heading">
                        <h2>Full-run results</h2>
                        <button
                          className="icon-button"
                          aria-label="Export results CSV"
                          onClick={() =>
                            download(
                              `${page}-results.csv`,
                              csv(
                                page === "cpu"
                                  ? result.processes
                                  : [result.metrics],
                              ),
                              "text/csv",
                            )
                          }
                        >
                          <Download size={18} />
                        </button>
                      </div>
                      <div className="metrics">
                        {Object.entries(result.metrics).map(([k, v]) => (
                          <div key={k}>
                            <span>{k.replaceAll("_", " ")}</span>
                            <b>
                              {fmt(v)}
                              {k.endsWith("percent") ? "%" : ""}
                            </b>
                          </div>
                        ))}
                      </div>
                      {page === "cpu" && <Table rows={result.processes} />}
                    </section>
                  )}
                  <section className="panel learning">
                    <div className="panel-heading">
                      <h2>
                        <BookOpen size={18} />
                        Understand the model
                      </h2>
                    </div>
                    <p>{notes[module].model}</p>
                    <div className="formula">{notes[module].formula}</div>
                    <p className="muted">{notes[module].tips}</p>
                  </section>
                </div>
              </div>
              <section className="panel scenario-panel">
                <div>
                  <h2>Keep your experiment</h2>
                  <p>Save in this browser or take a portable JSON copy.</p>
                </div>
                <div className="scenario-actions">
                  <input
                    aria-label="Scenario name"
                    value={scenarioName}
                    maxLength={80}
                    onChange={(e) => setScenarioName(e.target.value)}
                  />
                  <button onClick={save}>
                    <Save size={16} />
                    Save
                  </button>
                  <button
                    onClick={async () => {
                      try {
                        await api("validate", {
                          module: page,
                          algorithm,
                          data,
                        });
                        download(
                          `${page}-scenario.json`,
                          JSON.stringify(
                            {
                              version: 1,
                              name: scenarioName,
                              module: page,
                              algorithm,
                              data,
                            },
                            null,
                            2,
                          ),
                          "application/json",
                        );
                      } catch (e) {
                        setError((e as Error).message);
                      }
                    }}
                  >
                    <Download size={16} />
                    Export JSON
                  </button>
                </div>
              </section>
            </>
          )}
          <section className="panel saved-panel">
            <div className="panel-heading">
              <div>
                <h2>
                  <FolderOpen size={18} />
                  Saved scenarios
                </h2>
                <p>
                  Stored on this browser. Import a scenario to continue
                  elsewhere.
                </p>
              </div>
              <button onClick={() => upload.current?.click()}>
                <Upload size={16} />
                Import JSON
              </button>
              <input
                ref={upload}
                className="sr-only"
                aria-label="Import scenario file"
                type="file"
                accept=".json,application/json"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) void importFile(f);
                  e.target.value = "";
                }}
              />
            </div>
            {saved.length ? (
              <div className="saved-list">
                {saved.map((s, i) => (
                  <div key={i}>
                    <button onClick={() => load(s)}>
                      <FolderOpen size={16} />
                      <b>{s.name}</b>
                      <span>
                        {modules.find((m) => m.id === s.module)?.short} ·{" "}
                        {s.algorithm}
                      </span>
                    </button>
                    <button
                      className="icon-button"
                      aria-label={`Delete saved scenario ${s.name}`}
                      onClick={() => store(saved.filter((_, j) => i !== j))}
                    >
                      <X size={16} />
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <p className="muted tiny saved-empty">
                No saved experiments yet. Open a lab to create your first one.
              </p>
            )}
          </section>
          <footer>
            <span>Built to explore. Designed to explain.</span>
            <span>Educational simulations · No host OS control</span>
          </footer>
        </div>
      </main>
    </div>
  );
}
function ShieldIcon() {
  return (
    <span className="preset-symbol amber">
      <Check size={22} />
    </span>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
