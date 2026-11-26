import { Cpu, Layers, ShieldCheck, Blocks, HardDrive } from "lucide-react";
export type Module = "cpu" | "pages" | "banker" | "allocation" | "disk";
export type Data = Record<string, any>;
export const modules = [
  {
    id: "cpu" as Module,
    name: "CPU Scheduling",
    short: "CPU",
    icon: Cpu,
    color: "#5266e8",
    description:
      "Decide who runs next. Explore scheduling, fairness, and the cost of waiting.",
    tag: "6 algorithms",
  },
  {
    id: "pages" as Module,
    name: "Page Replacement",
    short: "Pages",
    icon: Layers,
    color: "#168e83",
    description:
      "Make room for the next page. Watch replacement policies manage limited frames.",
    tag: "3 algorithms",
  },
  {
    id: "banker" as Module,
    name: "Banker’s Algorithm",
    short: "Banker",
    icon: ShieldCheck,
    color: "#b87726",
    description:
      "Find a safe path forward. Examine resource claims and evaluate new requests.",
    tag: "Safety & requests",
  },
  {
    id: "allocation" as Module,
    name: "Memory Allocation",
    short: "Memory",
    icon: Blocks,
    color: "#9760cb",
    description:
      "Find the right fit. Allocate, free, and coalesce contiguous memory blocks.",
    tag: "3 algorithms",
  },
  {
    id: "disk" as Module,
    name: "Disk Scheduling",
    short: "Disk",
    icon: HardDrive,
    color: "#3185b6",
    description:
      "Follow the head. Compare service order and movement across a disk.",
    tag: "6 algorithms",
  },
];
export const algorithms: Record<Module, string[]> = {
  cpu: [
    "FCFS",
    "SJF",
    "SRTF",
    "Round Robin",
    "Priority",
    "Preemptive Priority",
  ],
  pages: ["FIFO", "LRU", "Optimal"],
  banker: ["Banker's Algorithm"],
  allocation: ["First Fit", "Best Fit", "Worst Fit"],
  disk: ["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK"],
};
export const presets: Record<
  Module,
  { name: string; note: string; data: Data }[]
> = {
  cpu: [
    {
      name: "The morning queue",
      note: "Staggered arrivals and competing priorities",
      data: {
        quantum: 2,
        processes: [
          { id: "P1", arrival: 0, burst: 7, priority: 3 },
          { id: "P2", arrival: 2, burst: 4, priority: 1 },
          { id: "P3", arrival: 4, burst: 1, priority: 2 },
          { id: "P4", arrival: 5, burst: 4, priority: 2 },
        ],
      },
    },
    {
      name: "Idle time & ties",
      note: "A delayed start and simultaneous arrivals",
      data: {
        quantum: 2,
        processes: [
          { id: "P1", arrival: 3, burst: 5, priority: 2 },
          { id: "P2", arrival: 3, burst: 2, priority: 2 },
          { id: "P3", arrival: 15, burst: 3, priority: 1 },
        ],
      },
    },
  ],
  pages: [
    {
      name: "Belady’s anomaly",
      note: "FIFO: 9 faults with 3 frames, 10 with 4",
      data: { frames: 3, references: [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5] },
    },
    {
      name: "Locality of reference",
      note: "Repeated pages reward recent-use tracking",
      data: { frames: 3, references: [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2] },
    },
  ],
  banker: [
    {
      name: "A safe system",
      note: "Five processes share three resource types",
      data: {
        available: [3, 3, 2],
        allocation: [
          [0, 1, 0],
          [2, 0, 0],
          [3, 0, 2],
          [2, 1, 1],
          [0, 0, 2],
        ],
        maximum: [
          [7, 5, 3],
          [3, 2, 2],
          [9, 0, 2],
          [2, 2, 2],
          [4, 3, 3],
        ],
      },
    },
    {
      name: "No safe sequence",
      note: "Claims cannot currently be satisfied",
      data: {
        available: [0, 0],
        allocation: [
          [1, 0],
          [0, 1],
        ],
        maximum: [
          [1, 1],
          [1, 1],
        ],
      },
    },
  ],
  allocation: [
    {
      name: "Split, free, repeat",
      note: "See adjacent blocks merge back together",
      data: {
        holes: [
          { start: 0, size: 500 },
          { start: 700, size: 300 },
        ],
        operations: [
          { type: "allocate", id: "A", size: 200 },
          { type: "allocate", id: "B", size: 100 },
          { type: "free", id: "A" },
          { type: "allocate", id: "C", size: 250 },
          { type: "free", id: "B" },
        ],
      },
    },
    {
      name: "Fragmentation trap",
      note: "Enough free memory, but no large enough hole",
      data: {
        holes: [
          { start: 0, size: 100 },
          { start: 200, size: 250 },
          { start: 600, size: 150 },
        ],
        operations: [
          { type: "allocate", id: "A", size: 120 },
          { type: "allocate", id: "B", size: 200 },
          { type: "free", id: "A" },
          { type: "allocate", id: "C", size: 300 },
        ],
      },
    },
  ],
  disk: [
    {
      name: "Across the platter",
      note: "A classic mixed-direction request queue",
      data: {
        head: 53,
        cylinders: 200,
        direction: "right",
        requests: [98, 183, 37, 122, 14, 124, 65, 67],
      },
    },
    {
      name: "Edges & duplicates",
      note: "Requests at the head and both boundaries",
      data: {
        head: 50,
        cylinders: 100,
        direction: "left",
        requests: [50, 50, 0, 99, 10, 90],
      },
    },
  ],
};
export const notes: Record<
  Module,
  { model: string; formula: string; tips: string }
> = {
  cpu: {
    model:
      "One CPU, integer time, no I/O or context-switch overhead. Lower priority numbers run first. Ties use arrival time, then input order. Round Robin admits boundary arrivals before requeueing.",
    formula:
      "Turnaround = completion − arrival · Waiting = turnaround − burst · Response = first start − arrival. Utilization = busy time / elapsed time from t=0.",
    tips: "Try SRTF against FCFS with a long first process. The ready queue is shown at the start of the selected dispatch interval; metrics describe the full run.",
  },
  pages: {
    model:
      "Demand paging with initially empty, stable physical frame slots. Optimal looks into future references and is a theoretical benchmark, not an implementable online policy.",
    formula:
      "Hits + faults = reference count · Hit ratio = hits / references · Fault ratio = faults / references.",
    tips: "Load Belady’s anomaly and compare FIFO with three and four frames. More memory can increase FIFO faults.",
  },
  banker: {
    model:
      "Maximum claims are declared in advance. A safe sequence guarantees possible completion under the model; an unsafe state does not by itself prove an actual deadlock.",
    formula:
      "Need = Maximum − Allocation. A process can finish when every Need entry ≤ Work. After finishing: Work = Work + Allocation.",
    tips: "A request must fit both remaining Need and Available and leave the tentative system safe. Rejected requests retain the original state. Successful requests can be explicitly applied to the editor.",
  },
  allocation: {
    model:
      "Variable-size free holes with explicit addresses. Gaps between the initial holes are unavailable. Allocation splits holes; freeing merges only adjacent free blocks. No compaction is performed.",
    formula:
      "Total free = sum of free holes · Largest hole = maximum free block · Fragmentation indicator = 1 − largest hole / total free (0 when none is free).",
    tips: "This indicator describes external fragmentation, not bytes wasted inside fixed partitions. Compare algorithms using the same operation sequence.",
  },
  disk: {
    model:
      "Cylinders are numbered 0 to N−1. SSTF ties use original request order. SCAN touches an endpoint only when there are remaining requests in the opposite direction; all policies stop when work is done.",
    formula:
      "Total head movement = Σ |next cylinder − current cylinder|. All boundary and circular wrap travel counts, including C-LOOK’s jump.",
    tips: "Equal-to-head requests are served first in sweep policies. Duplicates remain separate requests. C-LOOK wraps to the farthest pending request, then continues in the selected direction.",
  },
};
export const explanations: Record<string, string> = {
  FCFS: "Serve work in arrival/input order.",
  SJF: "Choose the shortest available burst, then run it to completion.",
  SRTF: "Always run the arrived process with the shortest remaining burst. Reconsider each tick.",
  "Round Robin":
    "Give each ready process up to one quantum, then move unfinished work to the back.",
  Priority:
    "Run the available process with the lowest priority number to completion.",
  "Preemptive Priority":
    "Reconsider every tick and run the highest-priority ready process (lowest number).",
  FIFO: "Replace the resident page that was loaded earliest.",
  LRU: "Replace the resident page whose last use was longest ago.",
  Optimal:
    "Replace the page whose next use is farthest in the future. Frame order breaks ties.",
  "Banker's Algorithm":
    "Repeatedly select the first unfinished process whose remaining need fits available work.",
  "First Fit": "Choose the first suitable free hole by address.",
  "Best Fit": "Choose the smallest suitable free hole; break ties by address.",
  "Worst Fit": "Choose the largest suitable free hole; break ties by address.",
  SSTF: "Serve the request nearest the current head position.",
  SCAN: "Sweep in one direction, touch the boundary if needed, and reverse.",
  "C-SCAN": "Sweep in one direction, wrap between boundaries, and continue.",
  LOOK: "Reverse at the last pending request in the current direction.",
  "C-LOOK":
    "Wrap between the outermost pending requests, then continue in one direction.",
};
export const copy = <T>(value: T): T => JSON.parse(JSON.stringify(value));
