"""Build a compressed, static nationwide catalogue from DataMeet's CC0 data.

The source is community-collected public timetable data. It is not a current
official operating feed, and it contains no live train positions or status.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import statistics
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / ".public-source-cache"
OUTPUT = ROOT / "data" / "public_railway_national_snapshot.json.gz"
SOURCE_ROOT = "https://raw.githubusercontent.com/datameet/railways/master/"
SOURCE_PAGE = "https://github.com/datameet/railways"

# These services form a small, fixed subset for the SimPy what-if examples.
# Every other schedule remains searchable in the national catalogue only.
SIMULATION_SERVICE_CODES = {
    "11058",
    "18238",
    "12618",
    "12780",
    "12642",
    "12722",
    "12652",
    "16032",
    "12406",
    "12410",
    "11057",
    "18237",
    "12617",
    "12919",
    "16787",
    "12137",
    "12779",
    "11077",
    "12641",
    "12651",
    "51816",
    "51832",
    "20171",
    "20172",
}
STATION_ALIASES = {"JHS": "VGLJ", "HBJ": "RKMP"}
DEFAULT_STATION_NAMES = {
    "VGLJ": "Virangana Lakshmibai Jhansi Junction",
    "RKMP": "Rani Kamalapati",
}


def _download_source(name: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if not path.exists():
        request = Request(
            SOURCE_ROOT + name,
            headers={"User-Agent": "RAILMIND-AI public-data snapshot builder"},
        )
        with urlopen(request, timeout=180) as response, path.open("wb") as target:
            while chunk := response.read(1024 * 1024):
                target.write(chunk)
    return path


def _load(name: str) -> Any:
    with _download_source(name).open("r", encoding="utf-8") as source:
        return json.load(source)


def _station_name(raw: str, code: str) -> str:
    if code in DEFAULT_STATION_NAMES:
        return DEFAULT_STATION_NAMES[code]
    return " ".join(raw.replace("_", " ").split()).title() or code


def _minute(value: Any) -> int | None:
    if value is None or str(value).strip().casefold() in {"", "none", "null", "nan"}:
        return None
    parts = str(value).split(":")
    if len(parts) < 2:
        return None
    try:
        hour, minute = int(parts[0]), int(parts[1])
        second = int(parts[2]) if len(parts) > 2 else 0
    except ValueError:
        return None
    if not (0 <= hour < 24 and 0 <= minute < 60 and 0 <= second < 60):
        return None
    return hour * 60 + minute


def _distance_km(left: dict[str, Any], right: dict[str, Any]) -> float:
    lat1, lon1 = left.get("latitude"), left.get("longitude")
    lat2, lon2 = right.get("latitude"), right.get("longitude")
    if None in (lat1, lon1, lat2, lon2):
        return 1.0
    radius_km = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    haversine = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return max(0.1, 2 * radius_km * math.asin(min(1.0, math.sqrt(haversine))))


def _segment_code(left: str, right: str) -> str:
    readable = f"SEG-{left}-{right}"
    if len(readable) <= 24:
        return readable
    digest = hashlib.sha1(f"{left}|{right}".encode(), usedforsecurity=False).hexdigest()[:16]
    return f"LNK-{digest}"


def _build_snapshot() -> dict[str, Any]:
    raw_stations = _load("stations.json").get("features", [])
    raw_trains = _load("trains.json").get("features", [])
    raw_schedules = _load("schedules.json")
    if not isinstance(raw_schedules, list):
        raise ValueError("DataMeet schedules.json did not contain an array.")

    stations: dict[str, dict[str, Any]] = {}
    for feature in raw_stations:
        properties = feature.get("properties") or {}
        source_code = str(properties.get("code") or "").strip().upper()
        if not source_code:
            continue
        code = STATION_ALIASES.get(source_code, source_code)
        coordinates = (feature.get("geometry") or {}).get("coordinates") or []
        longitude = float(coordinates[0]) if len(coordinates) > 1 else None
        latitude = float(coordinates[1]) if len(coordinates) > 1 else None
        record = {
            "code": code,
            "name": _station_name(str(properties.get("name") or code), code)[:120],
            "state": str(properties.get("state") or "")[:80] or None,
            "zone": str(properties.get("zone") or "")[:80] or None,
            "latitude": latitude,
            "longitude": longitude,
            "former_codes": [source_code] if source_code != code else [],
        }
        existing = stations.get(code)
        if existing is None:
            stations[code] = record
        else:
            for field in ("state", "zone", "latitude", "longitude"):
                if existing[field] is None and record[field] is not None:
                    existing[field] = record[field]
            existing["former_codes"] = sorted(
                set(existing["former_codes"] + record["former_codes"])
            )

    train_details: dict[str, dict[str, Any]] = {}
    for feature in raw_trains:
        properties = feature.get("properties") or {}
        number = str(properties.get("number") or "").strip()
        if not number:
            continue
        prior = train_details.get(number)
        if prior is None or int(properties.get("distance") or 0) > int(prior.get("distance") or 0):
            train_details[number] = properties

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in raw_schedules:
        number = str(row.get("train_number") or "").strip()
        station_code = str(row.get("station_code") or "").strip().upper()
        if number in train_details and STATION_ALIASES.get(station_code, station_code) in stations:
            grouped[number].append(row)

    services: list[dict[str, Any]] = []
    station_by_code = stations
    distance_samples: dict[tuple[str, str], list[float]] = defaultdict(list)
    rejected_service_count = 0
    for number, rows in grouped.items():
        # The source's numeric row id reflects the timetable's stop sequence and
        # avoids reordering repeated stations by their clock time.
        rows.sort(key=lambda row: int(row.get("id") or 0))
        raw_stops: list[dict[str, Any]] = []
        for row in rows:
            code = STATION_ALIASES.get(
                str(row.get("station_code") or "").upper(),
                str(row.get("station_code") or "").upper(),
            )
            if code not in station_by_code:
                continue
            day = max(1, int(row.get("day") or 1))
            raw_stops.append(
                {
                    "station_code": code,
                    "day": day,
                    "arrival": _minute(row.get("arrival")),
                    "departure": _minute(row.get("departure")),
                }
            )
        # Collapse only consecutive duplicate station rows from source noise.
        stops: list[dict[str, Any]] = []
        for stop in raw_stops:
            if stops and stop["station_code"] == stops[-1]["station_code"]:
                previous = stops[-1]
                if previous["arrival"] is None:
                    previous["arrival"] = stop["arrival"]
                if stop["departure"] is not None:
                    previous["departure"] = stop["departure"]
                previous["day"] = min(previous["day"], stop["day"])
            else:
                stops.append(stop)
        if len(stops) < 2 or stops[0]["station_code"] == stops[-1]["station_code"]:
            rejected_service_count += 1
            continue

        first_clock = stops[0]["departure"]
        if first_clock is None:
            first_clock = stops[0]["arrival"]
        if first_clock is None:
            rejected_service_count += 1
            continue
        base_day = stops[0]["day"]
        for stop in stops:
            stop["arrival_minute"] = (
                None
                if stop["arrival"] is None
                else (stop["day"] - base_day) * 1440 + stop["arrival"]
            )
            stop["departure_minute"] = (
                None
                if stop["departure"] is None
                else (stop["day"] - base_day) * 1440 + stop["departure"]
            )
        if any(
            value is not None and not 0 <= value < 20160
            for stop in stops
            for value in (stop["arrival_minute"], stop["departure_minute"])
        ) or any(
            stop["arrival_minute"] is not None
            and stop["departure_minute"] is not None
            and stop["arrival_minute"] > stop["departure_minute"]
            for stop in stops
        ):
            rejected_service_count += 1
            continue
        departure_minute = stops[0]["departure_minute"]
        if departure_minute is None:
            departure_minute = stops[0]["arrival_minute"]
        arrival_minute = stops[-1]["arrival_minute"]
        if arrival_minute is None:
            arrival_minute = stops[-1]["departure_minute"]
        if departure_minute is None or arrival_minute is None:
            rejected_service_count += 1
            continue
        # TrainService uses a clock-time origin and a relative, at-most-two-day
        # arrival value. Most routes fit; discard malformed/outlier records.
        if (
            departure_minute >= 1440
            or arrival_minute <= departure_minute
            or arrival_minute >= 20160
        ):
            rejected_service_count += 1
            continue

        hops = [
            _distance_km(
                station_by_code[left["station_code"]], station_by_code[right["station_code"]]
            )
            for left, right in zip(stops, stops[1:])
        ]
        published_distance = float(train_details[number].get("distance") or 0)
        scale = published_distance / sum(hops) if published_distance > 0 and sum(hops) > 0 else 1.0
        cumulative = 0.0
        formatted_stops = []
        for index, stop in enumerate(stops):
            if index:
                cumulative += hops[index - 1] * scale
            formatted_stops.append(
                {
                    "sequence": index,
                    "station_code": stop["station_code"],
                    "arrival_minute": stop["arrival_minute"],
                    "departure_minute": stop["departure_minute"],
                    "cumulative_distance_km": round(cumulative, 3),
                }
            )
        for left, right, distance in zip(formatted_stops, formatted_stops[1:], hops):
            source_code, destination_code = left["station_code"], right["station_code"]
            if source_code == destination_code:
                continue
            key = tuple(sorted((source_code, destination_code)))
            scaled_distance = right["cumulative_distance_km"] - left["cumulative_distance_km"]
            distance_samples[key].append(
                max(0.1, scaled_distance if scaled_distance > 0 else distance)
            )

        props = train_details[number]
        name = str(props.get("name") or rows[0].get("train_name") or f"Train {number}")[:160]
        name = name.replace("\ufffd", "–")
        source_type = str(props.get("type") or "Express")
        service_type = {
            "Exp": "Express",
            "SF": "Superfast Express",
            "Mail": "Mail Express",
            "Pass": "Passenger",
            "Raj": "Rajdhani Express",
            "Shat": "Shatabdi Express",
            "VB": "Vande Bharat",
            "DEMU": "DEMU",
            "MEMU": "MEMU",
        }.get(source_type, source_type)[:48]
        origin_code = STATION_ALIASES.get(
            str(props.get("from_station_code") or stops[0]["station_code"]).upper(),
            str(props.get("from_station_code") or stops[0]["station_code"]).upper(),
        )
        destination_code = STATION_ALIASES.get(
            str(props.get("to_station_code") or stops[-1]["station_code"]).upper(),
            str(props.get("to_station_code") or stops[-1]["station_code"]).upper(),
        )
        services.append(
            {
                "code": number,
                "name": name,
                "service_type": service_type,
                "full_origin_name": str(props.get("from_station_name") or origin_code).title()[
                    :160
                ],
                "full_destination_name": str(
                    props.get("to_station_name") or destination_code
                ).title()[:160],
                "origin_station_code": stops[0]["station_code"],
                "destination_station_code": stops[-1]["station_code"],
                "scheduled_departure_minute": int(departure_minute),
                "scheduled_arrival_minute": int(arrival_minute),
                "schedule_source": SOURCE_PAGE,
                "schedule_as_of": date.today().isoformat(),
                "is_partial_route": False,
                "simulation_active": number in SIMULATION_SERVICE_CODES,
                "stops": formatted_stops,
            }
        )
    # DataMeet does not contain current schedules for these two portfolio
    # examples. Preserve the prior, explicitly attributed static public snapshot
    # for them; they are not presented as live or source-complete routes.
    legacy_path = ROOT / "data" / "public_railway_snapshot.json"
    if legacy_path.exists():
        legacy_snapshot = json.loads(legacy_path.read_text(encoding="utf-8"))
        for legacy in legacy_snapshot.get("train_services", []):
            if legacy["code"] not in {"20171", "20172"} or any(
                item["code"] == legacy["code"] for item in services
            ):
                continue
            for station in legacy_snapshot.get("stations", []):
                if any(stop["station_code"] == station["code"] for stop in legacy["stops"]):
                    stations.setdefault(station["code"], station)
            legacy["name"] = legacy["name"].replace("\ufffd", "–")
            services.append(legacy)
            for left_stop, right_stop in zip(legacy["stops"], legacy["stops"][1:]):
                left, right = left_stop["station_code"], right_stop["station_code"]
                if left != right:
                    distance_samples[tuple(sorted((left, right)))].append(
                        max(
                            0.1,
                            right_stop["cumulative_distance_km"]
                            - left_stop["cumulative_distance_km"],
                        )
                    )

    services.sort(key=lambda service: service["code"])
    station_records = sorted(
        stations.values(),
        key=lambda item: (item["state"] or "", item["name"], item["code"]),
    )
    for index, station in enumerate(station_records):
        station["corridor_order"] = index

    track_segments = [
        {
            "code": _segment_code(left, right),
            "from_station_code": left,
            "to_station_code": right,
            "distance_km": round(float(statistics.median(samples)), 3),
            "max_speed_kph": 90,
            "track_count": 1,
            "bidirectional": True,
        }
        for (left, right), samples in sorted(distance_samples.items())
        if left in stations and right in stations
    ]
    active_service_codes = sorted(
        service["code"] for service in services if service["code"] in SIMULATION_SERVICE_CODES
    )
    for service in services:
        service.pop("simulation_active", None)

    return {
        "snapshot": {
            "name": "India public railway stations and static timetable catalogue",
            "dataset": "DataMeet datameet/railways",
            "license": "CC0 1.0 Universal",
            "snapshot_as_of": date.today().isoformat(),
            "dataset_source": SOURCE_PAGE,
            "source_snapshot_reference": "https://tools.kaiross.in/tools/train-between-stations",
            "station_aliases": STATION_ALIASES,
            "active_simulation_service_codes": active_service_codes,
            "note": (
                "This is the full set of usable station and scheduled-service records in the "
                "downloaded DataMeet snapshot, not a guarantee that every station or currently "
                "operating train in India is represented. The source does not provide verified "
                "record-level validity dates or live status. Schedules 20171/20172 are retained "
                "from an earlier separately linked public timetable snapshot."
            ),
            "model_note": (
                "Inter-station graph edges are inferred from consecutive timetable stops. "
                "Distances use station coordinates scaled to each train's published total route "
                "distance; speed, capacity, and bidirectional operation are illustrative only. "
                "Only active_simulation_service_codes are used for what-if simulations."
            ),
            "build_counts": {
                "raw_stations": len(raw_stations),
                "unique_stations": len(station_records),
                "raw_train_records": len(raw_trains),
                "usable_train_schedules": len(services),
                "accepted_stop_rows": sum(len(service["stops"]) for service in services),
                "rejected_train_records": rejected_service_count,
                "model_links": len(track_segments),
            },
        },
        "stations": station_records,
        "track_segments": track_segments,
        "train_services": services,
    }


def main() -> None:
    snapshot = _build_snapshot()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUTPUT, "wt", encoding="utf-8", compresslevel=7) as target:
        json.dump(snapshot, target, ensure_ascii=False, separators=(",", ":"))
        target.write("\n")
    summary = snapshot["snapshot"]["build_counts"]
    print(
        f"Wrote {OUTPUT}: {summary['unique_stations']} stations, "
        f"{summary['usable_train_schedules']} usable train schedules, "
        f"{summary['accepted_stop_rows']} timetable stops, "
        f"{summary['model_links']} illustrative links, "
        f"{len(snapshot['snapshot']['active_simulation_service_codes'])} simulation examples."
    )
    print(f"Compressed snapshot size: {OUTPUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
