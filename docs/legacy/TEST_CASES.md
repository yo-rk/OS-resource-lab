# Test cases and verification

Run `python3 -m unittest discover -s tests -v` from the project folder. On Windows use `py` instead of `python3`. The captured run passed 33 tests. Test names and actual outcomes are retained in `evidence/test_results.txt`.

| Coverage | Input or method | Expected outcome |
| --- | --- | --- |
| FCFS | A=5, B=2, C=1; all arrive at 0 | Waiting [0,5,7] |
| SJF | Same processes | Order C,B,A; waiting [3,1,0] |
| Round Robin | Same processes; quantum 2 | Completion [8,4,5]; waiting [3,2,4] |
| Slice boundary | A burst 4 at 0; B burst 1 at 2; quantum 2 | A,B,A |
| CPU idle and ties | Arrivals 3,3,10 with equal bursts | Initial and middle idle periods, stable tie order |
| Non-preemption | A burst 8 at 0; B burst 1 at 1 | B waits 7 under SJF |
| Large quantum | Quantum exceeds every burst | Same process metrics as FCFS |
| CPU randomized | 80 seeded workloads × 3 policies | Burst conservation, contiguous timeline, valid metric identities |
| Page reference baseline | 13 references, 3 frames | FIFO 10 faults; LRU 9 |
| Hit ordering | [1,2,1,3], 2 frames | FIFO evicts 1; LRU evicts 2 |
| Belady anomaly | [1,2,3,4,1,2,5,1,2,3,4,5] | FIFO faults increase from 9 to 10 as frames increase 3 to 4 |
| Single frame | [0,0,1,1] | 2 faults, 2 hits |
| Spare frames | [1,2,1], 5 frames | 2 faults; earlier snapshots stay unchanged |
| LRU oracle | 100 seeded workloads | Match independent backward-history eviction calculation |
| Disk baseline | Baseline queue at head 53 | FCFS 640; SSTF 236; SCAN right 331 |
| SSTF tie | [60,40] from 50 | Serve 60 first |
| SCAN left | [10,90] from 50, bounds 0–99 | Route 10,0,90; total 140 |
| SCAN empty forward side | [10] from 50, right, bounds 0–99 | Route 99,10 |
| SCAN stop | [60,90] from 50, right | Stop at 90 |
| Duplicate requests | [0,0], one-cylinder disk | Two serviced requests and zero movement |
| Disk randomized | 50 seeded queues × 3 policies | Every request served once; positions continuous |
| Banker baseline | Standard 5-process snapshot | Safe; P1,P3,P0,P2,P4 |
| Banker unsafe | Zero available, crossed needs | Unsafe and both unfinished |
| Banker zero need | First process holds all it needs | Finish it, release allocation, allow next process |
| Banker oracle | 70 seeded snapshots | Match exhaustive search through all process orders |
| Sample integrity | Every bundled JSON | Valid results and no mutation of inputs |
| Invalid data | Empty, negative, fractional, boolean and malformed matrix values | InputError |
| Duplicate IDs and oversized trace | Duplicate A; excessive RR slices | InputError |
| Disk/schema validation | Out-of-range positions, invalid direction, unknown fields | InputError |
| Module selection | Memory only, then absent CPU section | Two memory results; absent section rejected |
| Export and escaping | HTML-like workload name, repeated exports | Escaped HTML, identical JSON data, unique completed folders |
| CLI | Baseline then malformed JSON | Exit 0 then 2; readable error and log entry |
| Menu recovery | Invalid option, missing file, baseline run | Menu recovers and exports report |

Additional execution evidence includes `bash -n run.sh batch.sh`, a successful `bash batch.sh`, and generated HTML reports. Browser screenshot capture was unavailable in this environment. This verification was performed on Linux with Python 3.12. Cross-platform Windows execution must still be checked locally.
