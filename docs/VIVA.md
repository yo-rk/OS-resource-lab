# Viva preparation

**What does your project actually do?** It accepts workloads, simulates OS policies in Python, and displays traces, metrics, and comparisons through a React GUI.

**Does it control the operating system?** No. All states are simulated. Real scheduling also involves I/O, interrupts, overhead and hardware effects excluded here.

**Why a Python backend?** To preserve the original tested algorithms, keep validation and logic independent of UI, and expose a small reusable API.

**How does backward playback work?** The backend returns deterministic snapshots. The UI changes an index rather than undoing operations or rerunning the algorithm.

**What prevents stale results?** Input changes clear results and stop playback. A generation counter rejects responses from older requests.

**SJF versus SRTF?** SJF is non-preemptive and selects the smallest available burst. SRTF repeatedly selects the shortest remaining time and can preempt.

**Response versus waiting time?** Response is arrival to first execution. Waiting is total time spent ready but not executing; turnaround minus CPU burst in this model.

**What happens at a Round Robin boundary?** Arrivals at the boundary enter before the unfinished running process is requeued. Tests cover this convention.

**Why can FIFO show Belady’s anomaly?** FIFO lacks the stack/inclusion property. Adding a frame can change eviction order and increase faults for a particular reference string.

**Can Optimal page replacement be deployed directly?** It requires future references, so it is a theoretical lower-bound benchmark for the supplied finite trace.

**Is an unsafe state deadlocked?** Not necessarily. Unsafe means completion cannot be guaranteed if processes need their declared maxima. Actual requests may still allow progress.

**How is a Banker request handled?** Check request against remaining Need and Available, allocate to a copy, run the safety check, and reject unsafe requests without changing the original state.

**What does Apply granted state do?** It explicitly loads the evaluated candidate allocation into the editor. Merely evaluating a request does not silently overwrite the original workload.

**Internal versus external fragmentation?** This module uses variable-size holes and illustrates external fragmentation. Its indicator is one minus largest free hole divided by all free memory. It does not model fixed-partition internal waste.

**Why can allocation fail with enough total free memory?** A process needs one contiguous hole. Separate free holes cannot satisfy a single request without compaction, which is not modeled.

**SCAN versus LOOK?** SCAN travels to the boundary when reversal is needed; LOOK reverses at the last pending request. Circular variants continue in one direction after a wrap.

**Does wrap travel count?** Yes, for both C-SCAN and C-LOOK. The choice is documented so comparison totals are reproducible.

**How did you test correctness?** Hand-calculated examples, randomized conservation checks, validation tests, API tests, the original CLI/report suite, and direct browser workflows. See VERIFICATION.md for actual results.

**Where are experiments stored?** In the browser’s localStorage for that origin. JSON exports transfer scenarios between browsers; there is no database.

**Why not call it a production OS tool?** It is a bounded educational application. It does not implement real kernel scheduling or include public-service operational hardening.
