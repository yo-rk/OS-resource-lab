# 5–7 minute demonstration

1. **0:00–0:40 — Purpose.** Open Overview. Explain that this is a deterministic educational simulator, not a real OS controller. Open CPU Scheduling.
2. **0:40–2:00 — CPU decisions.** Run the morning queue with FCFS. Step forward to see waiting processes. Switch to SRTF and compare waiting/response times. Switch to Round Robin, play/pause, go backward, and change the quantum. Changing inputs clears old results.
3. **2:00–3:00 — Counterintuitive paging.** Open Page Replacement. Run Belady’s anomaly using FIFO with 3 frames (9 faults), then 4 frames (10 faults). Explain why more frames need not improve FIFO. Compare with Optimal and explain its future-knowledge assumption.
4. **3:00–4:15 — Safe resource requests.** Open Banker’s safe preset. Run and inspect Work/Need. Request `[1,0,2]` for P1; it is granted. Apply it or reset. From the original safe preset, request `[3,3,0]` for P4; it is rejected as unsafe and the original state is retained. Load the unsafe preset and distinguish unsafe from deadlocked.
5. **4:15–5:10 — Memory.** Run Split, free, repeat. Step through allocation and release. Explain addresses, gaps, splitting and coalescing. Compare Best Fit to First Fit on the same operation sequence.
6. **5:10–6:00 — Disk.** Run Across the platter. Open Compare algorithms: FCFS 640, SSTF 236, SCAN 331, C-SCAN 382, LOOK 299, C-LOOK 322 cylinders. Explain that wrap travel counts.
7. **6:00–6:40 — Reproducibility.** Name and save a scenario; export JSON and CSV. Show test command and documentation. Explain that the GitHub repository contains source and setup instructions; public hosting is optional.

Before presenting: run tests and build, launch locally, keep the terminal open, close unrelated browser tabs, and keep the initial scenario values unchanged when quoting the numbers above.
