import type { Data, Module } from "./data";
export const palette = [
  "#5869df",
  "#2b9b8b",
  "#b78234",
  "#9663ca",
  "#d66f82",
  "#3187b2",
];
export const fmt = (v: any): string =>
  typeof v === "number"
    ? Number.isInteger(v)
      ? String(v)
      : v.toFixed(2)
    : typeof v === "boolean"
      ? v
        ? "Yes"
        : "No"
      : Array.isArray(v)
        ? v.map((x) => fmt(x)).join(", ")
        : v === null
          ? "—"
          : typeof v === "object"
            ? JSON.stringify(v)
            : String(v);
export function Table({ rows }: { rows: Data[] }) {
  if (!rows.length) return <p className="muted">No rows yet.</p>;
  const keys = Object.keys(rows[0]);
  return (
    <div className="table-wrap">
      <table className="result-table">
        <thead>
          <tr>
            {keys.map((k) => (
              <th key={k}>{k.replaceAll("_", " ")}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {keys.map((k) => (
                <td key={k}>{fmt(r[k])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Visual({
  module,
  result,
  index,
  data,
}: {
  module: Module;
  result: Data;
  index: number;
  data: Data;
}) {
  const step = result.trace[index];
  if (!step) return null;
  if (module === "cpu") {
    const total = result.trace.at(-1).end;
    const color = (pid: string) =>
      palette[
        Math.max(
          0,
          data.processes.findIndex((p: any) => p.id === pid),
        ) % palette.length
      ];
    return (
      <>
        <div className="visual-title">
          <h3>CPU timeline</h3>
          <span className="pill">
            t = {step.start}–{step.end}
          </span>
        </div>
        <div className="chart-scroll">
          <svg
            className="gantt"
            viewBox="0 0 760 114"
            role="img"
            aria-label="CPU execution Gantt chart"
          >
            {result.trace.map((s: any, i: number) => {
              const x = 15 + (s.start / total) * 730,
                w = ((s.end - s.start) / total) * 730;
              return (
                <g key={i} opacity={i > index ? 0.15 : 1}>
                  <rect
                    x={x}
                    y={20}
                    width={Math.max(w - 1, 0.4)}
                    height={46}
                    rx={4}
                    fill={s.idle ? "#9ba4b6" : color(s.process)}
                  />
                  {w > 23 && (
                    <text
                      x={x + w / 2}
                      y={48}
                      textAnchor="middle"
                      fill="white"
                      fontSize="12"
                    >
                      {s.process}
                    </text>
                  )}
                  {(i === 0 || w > 28) && (
                    <text x={x} y={86} fontSize="12" fill="#68748a">
                      {s.start}
                    </text>
                  )}
                </g>
              );
            })}
            <text x={745} y={86} fontSize="12" textAnchor="end" fill="#68748a">
              {total}
            </text>
            <line
              x1={15 + (step.end / total) * 730}
              x2={15 + (step.end / total) * 730}
              y1={10}
              y2={72}
              stroke="#18263c"
              strokeDasharray="3 3"
            />
          </svg>
        </div>
        <div className="queue">
          <span>Ready at dispatch</span>
          {step.ready.length ? (
            step.ready.map((p: string) => (
              <span
                key={p}
                className="process-chip"
                style={{ borderColor: color(p), color: color(p) }}
              >
                {p}
              </span>
            ))
          ) : (
            <span className="muted">Queue empty</span>
          )}
        </div>
        <div className="state-grid">
          {step.states.map((p: any) => (
            <div
              className={"process-state " + p.state.replace(" ", "-")}
              key={p.id}
            >
              <b style={{ color: color(p.id) }}>{p.id}</b>
              <span>{p.state}</span>
              <small>{p.remaining} ticks remaining at dispatch</small>
            </div>
          ))}
        </div>
      </>
    );
  }
  if (module === "pages")
    return (
      <>
        <div className="visual-title">
          <h3>Physical frames</h3>
          <span className={"pill " + (step.result === "HIT" ? "good" : "warm")}>
            {step.result} · page {step.page}
          </span>
        </div>
        <div className="frames">
          {step.frames.map((v: number | null, i: number) => (
            <div
              key={i}
              className={"frame " + (v === step.page ? "active" : "")}
            >
              <span>Frame {i}</span>
              <b>{v ?? "—"}</b>
            </div>
          ))}
        </div>
        <h3>Reference history</h3>
        <div className="reference-history">
          {result.trace.map((s: any, i: number) => (
            <span
              key={i}
              className={
                (i > index ? "future" : s.result === "HIT" ? "hit" : "fault") +
                (i === index ? " current" : "")
              }
              title={`Step ${i + 1}: ${s.result}`}
            >
              <b>{s.page}</b>
              <small>{i > index ? "·" : s.result === "HIT" ? "H" : "F"}</small>
            </span>
          ))}
        </div>
        <p className="muted tiny">
          H = hit · F = fault · Outlined reference is the current step.
        </p>
      </>
    );
  if (module === "banker")
    return (
      <>
        <div className="visual-title">
          <h3>Safety trace</h3>
          <span className={"pill " + (result.metrics.safe ? "good" : "warm")}>
            {result.metrics.safe ? "Safe sequence exists" : "Unsafe state"}
          </span>
        </div>
        <div className="banker-work">
          <div>
            <span>Work before</span>
            <b>[ {step.work_before.join(", ")} ]</b>
          </div>
          <div>
            <span>Work after</span>
            <b>[ {step.work_after.join(", ")} ]</b>
          </div>
        </div>
        <h3>Finished processes</h3>
        <div className="queue">
          {data.allocation.map((_: any, i: number) => (
            <span
              key={i}
              className={
                "process-chip " +
                (step.finished.includes(`P${i}`) ? "finished" : "")
              }
            >
              P{i} {step.finished.includes(`P${i}`) ? "✓" : "·"}
            </span>
          ))}
        </div>
        <h3>
          Need matrix{" "}
          {result.decision?.startsWith("Granted")
            ? "after granted request"
            : ""}
        </h3>
        <Table
          rows={result.need.map((r: number[], i: number) => ({
            process: `P${i}`,
            ...Object.fromEntries(r.map((v, j) => [`R${j}`, v])),
          }))}
        />
        <p className="muted tiny">
          Full-run sequence: {result.sequence.join(" → ") || "none"}
        </p>
      </>
    );
  if (module === "allocation") {
    const end = Math.max(...data.holes.map((h: any) => h.start + h.size));
    return (
      <>
        <div className="visual-title">
          <h3>Memory address map</h3>
          <span className={"pill " + (step.success ? "good" : "warm")}>
            {step.success ? "Operation completed" : "Operation rejected"}
          </span>
        </div>
        <div className="chart-scroll">
          <svg
            viewBox="0 0 760 115"
            role="img"
            aria-label="Address-based memory map"
          >
            <rect x="15" y="25" width="730" height="46" fill="#e8ecf2" />
            {step.blocks.map((b: any, i: number) => {
              const x = 15 + (b.start / end) * 730,
                w = (b.size / end) * 730;
              return (
                <g key={i}>
                  <rect
                    x={x}
                    y="25"
                    width={Math.max(0.5, w - 1)}
                    height="46"
                    fill={
                      b.id
                        ? palette[
                            (b.id.charCodeAt(0) + b.start) % palette.length
                          ]
                        : "#d4e9e3"
                    }
                  />
                  {w > 35 && (
                    <text
                      x={x + w / 2}
                      y="53"
                      textAnchor="middle"
                      fontSize="12"
                      fill={b.id ? "white" : "#246153"}
                    >
                      {b.id ?? "Free"}
                    </text>
                  )}
                  {w > 35 && (
                    <text x={x} y="90" fill="#68748a" fontSize="12">
                      {b.start}
                    </text>
                  )}
                </g>
              );
            })}
            <text x="745" y="90" textAnchor="end" fill="#68748a" fontSize="12">
              {end}
            </text>
          </svg>
        </div>
        <p className="muted tiny">
          Green = free · Gray = unavailable address range · Colored blocks =
          allocated.
        </p>
        <div className="mini-stats">
          <div>
            <b>{step.total_free}</b>
            <span>Total free</span>
          </div>
          <div>
            <b>{step.largest_hole}</b>
            <span>Largest hole</span>
          </div>
          <div>
            <b>{(step.external_fragmentation * 100).toFixed(1)}%</b>
            <span>Fragmentation indicator</span>
          </div>
        </div>
        <Table
          rows={step.blocks.map((b: any) => ({
            start: b.start,
            end: b.start + b.size - 1,
            size: b.size,
            owner: b.id ?? "Free",
          }))}
        />
      </>
    );
  }
  const max = Math.max(1, data.cylinders - 1),
    path = [
      data.head,
      ...result.trace.slice(0, index + 1).map((s: any) => s.to),
    ],
    n = Math.max(1, result.trace.length);
  const points = path
    .map(
      (p: number, i: number) => `${50 + (p / max) * 650},${30 + (i / n) * 230}`,
    )
    .join(" ");
  return (
    <>
      <div className="visual-title">
        <h3>Disk head movement</h3>
        <span className="pill">Cylinder {step.to}</span>
      </div>
      <svg
        className="disk-chart"
        viewBox="0 0 760 300"
        role="img"
        aria-label="Disk head movement by service order"
      >
        {[0, 0.25, 0.5, 0.75, 1].map((t) => (
          <g key={t}>
            <line
              x1={50 + t * 650}
              x2={50 + t * 650}
              y1="28"
              y2="270"
              stroke="#e6eaf1"
            />
            <text
              x={50 + t * 650}
              y="18"
              textAnchor="middle"
              fontSize="12"
              fill="#68748a"
            >
              {Math.round(t * max)}
            </text>
          </g>
        ))}
        <polyline
          fill="none"
          stroke="#5869df"
          strokeWidth="2.5"
          points={points}
        />
        {path.map((p: number, i: number) => (
          <g key={i}>
            <circle
              cx={50 + (p / max) * 650}
              cy={30 + (i / n) * 230}
              r="4"
              fill={i === path.length - 1 ? "#142238" : "#5869df"}
            />
            <text
              x={50 + (p / max) * 650 + 8}
              y={34 + (i / n) * 230}
              fontSize="11"
              fill="#526079"
            >
              {p}
            </text>
          </g>
        ))}
        <text x="15" y="290" fill="#68748a" fontSize="12">
          Top to bottom: service order · Horizontal axis: cylinder
        </text>
      </svg>
      <div className="queue">
        <span>Travel so far</span>
        <strong>
          {result.trace
            .slice(0, index + 1)
            .reduce((a: number, s: any) => a + s.movement, 0)}{" "}
          cylinders
        </strong>
      </div>
    </>
  );
}
