# Phase 4: disruptions and delay propagation

> **Updated by Phase 10:** The original examples below used fictional services. The current study network includes 24 static public schedule records. A 20-minute departure delay is injected into 20171; the larger timetable may propagate modeled waiting to other services. Closing the modeled bridge `SEG-RKMP-VGLJ` disconnects RKMP and cancels the two Vande Bharat services in this graph.

## Scope

The original Phase 4 compared baseline train runs with two deterministic synthetic scenarios:

1. Add a 20-minute departure delay to SVC-001. Segment capacity is enforced, so SVC-002 waits for the single-track SEG-C-D and inherits a delay.
2. Block SEG-A-B for the run. SVC-001 has no remaining route and is marked cancelled; SVC-002 remains on its route.

No scenario is persisted. Current editor-created what-if runs are recalculated in memory and cannot change the stored timetable.

## API

With the API running, open <http://127.0.0.1:8000/api/v1/disruptions/demo>. Each scenario includes:

- Baseline and disrupted route summaries and event timelines.
- Per-service outcome, direct delay, arrival change, and a short explanation.
- A waiting event when a train queues for a capacity-limited segment.
- Cancellation status when a closure removes every valid route.

The same scenarios are available in the interactive documentation at <http://127.0.0.1:8000/docs>.

## Rules and limits

- Segment occupancy uses the synthetic track_count as the SimPy resource capacity.
- Segment closures apply for the full scenario run.
- Delay propagation occurs only when a train must wait for segment capacity.
- This does not model signalling, acceleration, dispatch decisions, or real railway operations.
- The timetable is a dated public snapshot; track limits and outcomes are educational model data.

## Verification

- A modeled 20-minute departure delay is injected into 20171; timetable capacity may produce propagated waiting elsewhere in the expanded model.
- Blocking SEG-RKMP-VGLJ disconnects RKMP and cancels the two services whose modeled endpoints require it.
- Repeated scenario execution returns stable results.
- Automated tests cover both the disruption engine and the API response.

Run the project checks from PowerShell:

~~~powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check src tests migrations
~~~
