# Algorithms, models and conventions

## CPU

Single CPU, integer time, no I/O, zero switching overhead. Lower priority numbers are higher priority. General ties use arrival time, then original input position.

- FCFS: FIFO ready queue, non-preemptive.
- SJF: smallest original burst among arrived processes, non-preemptive.
- SRTF: smallest remaining burst among arrived processes, reconsidered every tick.
- Round Robin: up to one quantum per dispatch. New arrivals during a slice and at its boundary join before the unfinished process is requeued.
- Priority: minimum priority number, run to completion.
- Preemptive Priority: reconsider every tick. Equal priority follows arrival/input order.

When no process is ready, jump to the next arrival and record IDLE. Contiguous same-process ticks in preemptive policies are merged for presentation. Queue and process-state cards describe **the start of the selected dispatch interval**; the Gantt chart reveals that interval through its end. Summary metrics always describe the entire workload.

Turnaround = completion − arrival. Waiting = turnaround − burst. Response = first CPU start − arrival. Utilization = total burst / final completion time × 100, including initial idle time from t=0. Throughput = process count / final completion time.

Limits: 30 processes; arrival ≤ 1,000; burst 1–500; priority 0–100; quantum 1–1,000; total burst ≤ 2,000. IDs must be unique printable text, 1–20 characters, excluding IDLE.

## Page replacement

Initially empty, fixed physical frame slots. Page IDs 0–999. FIFO evicts earliest load; hits do not change its load order. LRU evicts least recent use and updates use time on hits. Optimal evicts farthest future use (never-used-again = infinity); slot order breaks ties.

Optimal is an offline benchmark requiring knowledge of the future. Hits + faults = reference count. Ratios are fractions from 0 to 1. Limits: 1–12 frames, 1–100 references.

Belady preset `[1,2,3,4,1,2,5,1,2,3,4,5]`: FIFO has 9 faults with 3 frames and 10 with 4 frames.

## Banker

Need = Maximum − Allocation. Start Work = Available and all Finish entries false. Choose the first unfinished process (input order) whose entire Need vector ≤ Work, simulate its completion, release its allocation, and repeat. Safe means all can finish in some order under declared maximum claims.

An unsafe state is not proof of an existing deadlock. The simulator permits maximum claims larger than total resources to illustrate an infeasible/unsafe claim; Allocation must never exceed Maximum.

A request must be non-negative, no greater than remaining Need, no greater than Available, and leave a safe tentative state. Failure retains the original state. A successful evaluation returns a candidate state; **Apply granted state** explicitly loads it into the editor. Tests assert the original input is not mutated.

Limits: 1–12 processes, 1–6 resource types, values 0–1,000. Matrix shapes must agree. Resource columns can be added/removed in the GUI.

## Contiguous memory

Variable-size holes with explicit start and size. Gaps between initial holes represent unavailable memory. Adjacent free holes merge, including at initialization. Blocks use half-open intervals `[start, start+size)`; the table displays the inclusive last address `start+size−1`.

First Fit chooses the first adequate hole by address. Best Fit chooses the smallest adequate hole; Worst Fit chooses the largest. Size ties use address. Allocation splits a hole. Freeing releases the active ID and coalesces adjacent holes. Duplicate active IDs, freeing unknown IDs, and no-fit allocations are recorded as failed operations without altering the map.

Free memory = sum of free-hole sizes. Largest hole = maximum free-hole size or zero. External fragmentation indicator = `1 − largest / total_free`, or zero if no free memory remains. This is a descriptive fraction, not internal fragmentation and not a universal wasted-byte measurement. No compaction occurs. Total managed bytes remain conserved across operations; unavailable gaps are excluded.

Limits: 20 non-overlapping initial holes, 100 operations. Addresses 0–100,000; positive sizes ≤ 100,000.

## Disk

Cylinder range is `0..cylinders−1`. FCFS retains input order. SSTF chooses minimum distance from current head, breaking ties by original request order. Sweep algorithms serve requests at the starting head first and preserve duplicates as separate requests.

SCAN moves to the directional boundary only when requests remain on the other side, then reverses. LOOK reverses at the last requested cylinder. C-SCAN touches the boundary, wraps to the opposite boundary, then continues in the same direction. C-LOOK jumps to the farthest remaining request and continues in the original direction. The trace records a wrap move and then a zero-distance service for the destination request.

All policies stop as soon as the workload finishes. Every movement, including wrap travel, counts toward total head movement. Average movement divides total movement by request count, not by trace-row count.

Limits: 1–100 requests; 1–10,000 cylinders. Every request and starting head must be in range.

## Complexity of this implementation

CPU preemptive policies scan up to n processes per tick: O(Tn); other policies operate per dispatch. Queue/state trace reconstruction adds work per emitted interval. Paging uses linear scans of frames; Optimal also searches future references. Banker scans unfinished processes repeatedly: O(n²r). Memory fitting/coalescing scans current blocks per operation. SSTF is O(n²); sweep disk policies sort in O(n log n). These bounded educational implementations favor readable traces over large-scale optimization. Comparisons report algorithmic results, not runtime benchmarks.
