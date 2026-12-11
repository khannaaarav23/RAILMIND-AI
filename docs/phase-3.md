# Phase 3: deterministic train movement

## Scope

Phase 3 turns the synthetic stations, track links, and timetable into a small digital-twin simulation. NetworkX selects the route with the lowest modeled running time. SimPy advances active train services through that route and emits a chronological event timeline.

The simulation is deterministic: the same network and timetable produce the same routes and event sequence. It is stateless; simulation results are returned by the API and are not written to MySQL.

## API

With the API running, open:

- <http://127.0.0.1:8000/api/v1/simulation/demo> for route summaries and events.
- <http://127.0.0.1:8000/docs> for the interactive API documentation.

Each train summary includes its selected station route, scheduled and simulated arrival times, running time, and schedule deviation. A negative schedule deviation means the idealized run arrives early; a positive value means it arrives late.

Events record departure, entry to a track segment, exit from a segment, and arrival. Times are minutes after midnight.

## Assumptions and limits

- Segment running time is distance divided by its maximum speed.
- The baseline simulation endpoint does not enforce capacity conflicts; Phase 4 disruption comparisons enforce the track count for each segment.
- Acceleration, dwell time, signalling, and disruption effects are not modeled.
- Timetable values and network data are fictional.
- This educational simulation is not an operational railway tool.

These assumptions explain why the idealized train runs can arrive earlier than the scheduled arrival times.

## Verification

- Repeated runs with the same inputs return identical event timelines.
- Bidirectional segments are traversable in either direction.
- Missing routes produce a clear simulation input error.
- The API test confirms that the seeded corridor produces two train runs and a 14-event timeline.

Run the project checks from PowerShell:

~~~powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check src tests migrations
~~~
