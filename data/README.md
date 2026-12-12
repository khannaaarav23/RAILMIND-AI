# Public railway snapshot provenance

## Nationwide timetable catalogue

The application seed uses the compressed `public_railway_national_snapshot.json.gz`, built from the public files in [DataMeet's Indian Railways repository](https://github.com/datameet/railways). The repository identifies its data as **CC0**. The current generated snapshot contains:

- **8,990 unique station records** with public names/codes and coordinates where supplied.
- **4,995 usable train schedules** with train numbers, route stops, and scheduled arrival/departure values.
- **380,034 timetable stop rows** across those schedules.
- **9,984 inferred graph links** derived from consecutive scheduled stops.
- **21 selected services** enabled for the educational simulation examples.

The source is community-collected and its records do not include reliable per-record timetable-validity dates. The snapshot's `snapshot_as_of` field is the local import/build date; it does **not** mean the schedules were in force on that date. These are the usable records in the downloaded source, not a guarantee that every station or currently operating train in India is included. 20171/20172 are preserved from earlier separately linked public schedule listings when absent from the DataMeet files.

## Map and simulation limits

Station coordinates come from the public dataset where available. A graph link is inferred from adjacent timetable stops; the map draws straight connections between station coordinates. Its estimated distance uses geographic hops scaled to the train's published total route distance. **These are not surveyed railway alignments.** Track speed, track count, and bidirectionality are illustrative values. The simulation runs only the 21 selected service records and remains an educational what-if model, not an operational railway tool.

The file `public_railway_snapshot.json` is a compact 59-station fixture used by unit tests. Normal local seeding reads the compressed nationwide file.

## Refresh the source snapshot

From the repository root:

~~~powershell
.\.venv\Scripts\python.exe scripts\build_public_snapshot.py
~~~

This downloads only the public DataMeet station, train, and schedule JSON files into the ignored `data/.public-source-cache/` folder, then produces the compressed snapshot. Review the count summary and provenance before committing any refresh. The compressed snapshot is approximately 7 MB; the ignored raw cache is approximately 98 MB and may be deleted when no longer needed.

## Prohibited data

Do not add confidential CRIS code, documents, datasets, credentials, internal-system information, or private personal data. This project does not access railway internal systems or live-running feeds.
