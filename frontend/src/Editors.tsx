import { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import type { Data, Module } from "./data";
export function NumberField({
  label,
  value,
  onChange,
  min = 0,
  max = 100000,
}: {
  label: string;
  value: number;
  onChange: (n: number) => void;
  min?: number;
  max?: number;
}) {
  return (
    <label className="field">
      <span>{label}</span>
      <input
        aria-label={label}
        type="number"
        min={min}
        max={max}
        value={Number.isFinite(value) ? value : ""}
        onChange={(e) =>
          onChange(e.target.value === "" ? NaN : Number(e.target.value))
        }
      />
    </label>
  );
}
function ListField({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number[];
  onChange: (n: number[]) => void;
}) {
  const [draft, setDraft] = useState(value.join(", "));
  useEffect(() => {
    const parsed = draft.trim()
      ? draft
          .split(/[\s,]+/)
          .filter(Boolean)
          .map(Number)
      : [];
    if (JSON.stringify(parsed) !== JSON.stringify(value))
      setDraft(value.join(", "));
  }, [value]);
  return (
    <label className="field">
      <span>{label}</span>
      <textarea
        aria-label={label}
        rows={2}
        value={draft}
        onChange={(e) => {
          setDraft(e.target.value);
          onChange(
            e.target.value.trim()
              ? e.target.value
                  .split(/[\s,]+/)
                  .filter(Boolean)
                  .map(Number)
              : [],
          );
        }}
      />
      <small>Separate integer values with commas or spaces.</small>
    </label>
  );
}
export function Editor({
  module,
  data,
  setData,
}: {
  module: Module;
  data: Data;
  setData: (d: Data) => void;
}) {
  const update = (key: string, value: any) =>
    setData({ ...data, [key]: value });
  if (module === "cpu")
    return (
      <>
        <div className="table-wrap">
          <table className="edit-table">
            <thead>
              <tr>
                <th>Process</th>
                <th>Arrival</th>
                <th>Burst</th>
                <th>Priority</th>
                <th>
                  <span className="sr-only">Remove</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {data.processes.map((p: any, i: number) => (
                <tr key={i}>
                  {["id", "arrival", "burst", "priority"].map((k) => (
                    <td key={k}>
                      <input
                        aria-label={`Process ${i + 1} ${k}`}
                        type={k === "id" ? "text" : "number"}
                        value={
                          typeof p[k] === "number" && !Number.isFinite(p[k])
                            ? ""
                            : p[k]
                        }
                        onChange={(e) =>
                          update(
                            "processes",
                            data.processes.map((r: any, j: number) =>
                              j === i
                                ? {
                                    ...r,
                                    [k]:
                                      k === "id"
                                        ? e.target.value
                                        : e.target.value === ""
                                          ? NaN
                                          : Number(e.target.value),
                                  }
                                : r,
                            ),
                          )
                        }
                      />
                    </td>
                  ))}
                  <td>
                    <button
                      className="icon-button"
                      aria-label={`Remove process ${i + 1}`}
                      disabled={data.processes.length === 1}
                      onClick={() =>
                        update(
                          "processes",
                          data.processes.filter((_: any, j: number) => j !== i),
                        )
                      }
                    >
                      <Trash2 size={15} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <button
          className="text-button"
          disabled={data.processes.length >= 30}
          onClick={() => {
            let n = 1;
            while (data.processes.some((p: any) => p.id === `P${n}`)) n++;
            update("processes", [
              ...data.processes,
              { id: `P${n}`, arrival: 0, burst: 3, priority: 1 },
            ]);
          }}
        >
          <Plus size={16} />
          Add process
        </button>
        <NumberField
          label="Time quantum (Round Robin)"
          value={data.quantum}
          min={1}
          max={1000}
          onChange={(n) => update("quantum", n)}
        />
        <p className="muted tiny">
          Lower priority number = higher priority. Maximum total burst: 2,000
          ticks.
        </p>
      </>
    );
  if (module === "pages")
    return (
      <>
        <ListField
          label="Page reference string"
          value={data.references}
          onChange={(v) => update("references", v)}
        />
        <NumberField
          label="Physical frames"
          value={data.frames}
          min={1}
          max={12}
          onChange={(n) => update("frames", n)}
        />
        <p className="muted tiny">
          Up to 100 references, page IDs 0–999, and 12 frames.
        </p>
      </>
    );
  if (module === "disk")
    return (
      <>
        <ListField
          label="Request queue"
          value={data.requests}
          onChange={(v) => update("requests", v)}
        />
        <div className="field-pair">
          <NumberField
            label="Initial head"
            value={data.head}
            onChange={(n) => update("head", n)}
          />
          <NumberField
            label="Cylinder count"
            value={data.cylinders}
            min={1}
            max={10000}
            onChange={(n) => update("cylinders", n)}
          />
        </div>
        <label className="field">
          <span>Initial direction</span>
          <select
            value={data.direction}
            onChange={(e) => update("direction", e.target.value)}
          >
            <option value="right">Right · increasing cylinders</option>
            <option value="left">Left · decreasing cylinders</option>
          </select>
        </label>
      </>
    );
  if (module === "banker")
    return (
      <>
        <ListField
          label="Available resources"
          value={data.available}
          onChange={(v) => update("available", v)}
        />
        <p className="muted tiny">
          Columns represent resource types R0, R1, … Keep both matrices the same
          width.
        </p>
        {["allocation", "maximum"].map((key) => (
          <div key={key}>
            <h3>{key === "allocation" ? "Allocation" : "Maximum claims"}</h3>
            <div className="table-wrap">
              <table className="edit-table matrix">
                <thead>
                  <tr>
                    <th>Process</th>
                    {data[key][0].map((_: any, j: number) => (
                      <th key={j}>R{j}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data[key].map((row: number[], i: number) => (
                    <tr key={i}>
                      <td>P{i}</td>
                      {row.map((v, j) => (
                        <td key={j}>
                          <input
                            type="number"
                            min={0}
                            aria-label={`${key} P${i} R${j}`}
                            value={Number.isFinite(v) ? v : ""}
                            onChange={(e) =>
                              update(
                                key,
                                data[key].map((r: number[], ri: number) =>
                                  ri === i
                                    ? r.map((x, c) =>
                                        c === j
                                          ? e.target.value === ""
                                            ? NaN
                                            : Number(e.target.value)
                                          : x,
                                      )
                                    : r,
                                ),
                              )
                            }
                          />
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))}
        <div className="button-row">
          <button
            onClick={() =>
              setData({
                ...data,
                allocation: [...data.allocation, data.available.map(() => 0)],
                maximum: [...data.maximum, data.available.map(() => 0)],
              })
            }
            disabled={data.allocation.length >= 12}
          >
            Add process
          </button>
          <button
            disabled={data.allocation.length <= 1}
            onClick={() =>
              setData({
                ...data,
                allocation: data.allocation.slice(0, -1),
                maximum: data.maximum.slice(0, -1),
              })
            }
          >
            Remove last
          </button>
        </div>
        <div className="button-row">
          <button
            disabled={data.available.length >= 6}
            onClick={() =>
              setData({
                ...data,
                available: [...data.available, 0],
                allocation: data.allocation.map((r: number[]) => [...r, 0]),
                maximum: data.maximum.map((r: number[]) => [...r, 0]),
              })
            }
          >
            Add resource
          </button>
          <button
            disabled={data.available.length <= 1}
            onClick={() =>
              setData({
                ...data,
                available: data.available.slice(0, -1),
                allocation: data.allocation.map((r: number[]) =>
                  r.slice(0, -1),
                ),
                maximum: data.maximum.map((r: number[]) => r.slice(0, -1)),
              })
            }
          >
            Remove resource
          </button>
        </div>
      </>
    );
  return (
    <>
      <h3>Initial free holes</h3>
      <div className="table-wrap">
        <table className="edit-table">
          <thead>
            <tr>
              <th>Start address</th>
              <th>Size</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {data.holes.map((h: any, i: number) => (
              <tr key={i}>
                {["start", "size"].map((k) => (
                  <td key={k}>
                    <input
                      type="number"
                      aria-label={`Hole ${i + 1} ${k}`}
                      value={Number.isFinite(h[k]) ? h[k] : ""}
                      onChange={(e) =>
                        update(
                          "holes",
                          data.holes.map((r: any, j: number) =>
                            i === j
                              ? {
                                  ...r,
                                  [k]:
                                    e.target.value === ""
                                      ? NaN
                                      : Number(e.target.value),
                                }
                              : r,
                          ),
                        )
                      }
                    />
                  </td>
                ))}
                <td>
                  <button
                    aria-label={`Remove hole ${i + 1}`}
                    className="icon-button"
                    disabled={data.holes.length === 1}
                    onClick={() =>
                      update(
                        "holes",
                        data.holes.filter((_: any, j: number) => i !== j),
                      )
                    }
                  >
                    <Trash2 size={15} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <button
        className="text-button"
        disabled={data.holes.length >= 20}
        onClick={() =>
          update("holes", [
            ...data.holes,
            {
              start:
                Math.max(...data.holes.map((h: any) => h.start + h.size)) + 100,
              size: 100,
            },
          ])
        }
      >
        <Plus size={16} />
        Add hole
      </button>
      <h3>Operation sequence</h3>
      <div className="operations">
        {data.operations.map((op: any, i: number) => (
          <div className="operation" key={i}>
            <span className="muted">{i + 1}</span>
            <select
              aria-label={`Operation ${i + 1} type`}
              value={op.type}
              onChange={(e) =>
                update(
                  "operations",
                  data.operations.map((o: any, j: number) =>
                    j === i
                      ? {
                          type: e.target.value,
                          id: o.id,
                          ...(e.target.value === "allocate"
                            ? { size: 100 }
                            : {}),
                        }
                      : o,
                  ),
                )
              }
            >
              <option value="allocate">Allocate</option>
              <option value="free">Free</option>
            </select>
            <input
              aria-label={`Operation ${i + 1} process`}
              value={op.id}
              onChange={(e) =>
                update(
                  "operations",
                  data.operations.map((o: any, j: number) =>
                    j === i ? { ...o, id: e.target.value } : o,
                  ),
                )
              }
            />
            {op.type === "allocate" ? (
              <input
                type="number"
                aria-label={`Operation ${i + 1} size`}
                value={Number.isFinite(op.size) ? op.size : ""}
                onChange={(e) =>
                  update(
                    "operations",
                    data.operations.map((o: any, j: number) =>
                      j === i
                        ? {
                            ...o,
                            size:
                              e.target.value === ""
                                ? NaN
                                : Number(e.target.value),
                          }
                        : o,
                    ),
                  )
                }
              />
            ) : (
              <span className="muted tiny">release</span>
            )}
            <button
              className="icon-button"
              aria-label={`Remove operation ${i + 1}`}
              disabled={data.operations.length === 1}
              onClick={() =>
                update(
                  "operations",
                  data.operations.filter((_: any, j: number) => i !== j),
                )
              }
            >
              <Trash2 size={15} />
            </button>
          </div>
        ))}
      </div>
      <button
        className="text-button"
        disabled={data.operations.length >= 100}
        onClick={() =>
          update("operations", [
            ...data.operations,
            {
              type: "allocate",
              id: `P${data.operations.length + 1}`,
              size: 100,
            },
          ])
        }
      >
        <Plus size={16} />
        Add operation
      </button>
    </>
  );
}
export function RequestEditor({
  data,
  onEvaluate,
  disabled,
}: {
  data: Data;
  onEvaluate: (r: Data) => void;
  disabled: boolean;
}) {
  const [process, setProcess] = useState(0),
    [resources, setResources] = useState(data.available.map(() => 0));
  return (
    <div className="request-box">
      <h3>Evaluate a resource request</h3>
      <label className="field">
        <span>Requesting process</span>
        <select
          value={process}
          onChange={(e) => setProcess(Number(e.target.value))}
        >
          {data.allocation.map((_: any, i: number) => (
            <option value={i} key={i}>
              P{i}
            </option>
          ))}
        </select>
      </label>
      <ListField
        label="Requested resources"
        value={resources}
        onChange={setResources}
      />
      <button
        disabled={disabled}
        onClick={() => onEvaluate({ process, resources })}
      >
        Evaluate request
      </button>
    </div>
  );
}
