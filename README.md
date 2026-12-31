# Recent Earthquake Collector

A small Python script that collects recent earthquakes from the public USGS feed and saves them to a csv file.

Each row has the event id, time in UTC, magnitude, place, depth, latitude, longitude, tsunami flag and event link.

## Run

No extra package is needed. Python 3.10 or newer is enough.

```bash
python3 collect_earthquakes.py
```

This saves the last 7 days of events with magnitude 4.5 or more to `earthquakes.csv`.

## Options

```bash
python3 collect_earthquakes.py --days 30 --min-magnitude 6 --limit 50
python3 collect_earthquakes.py --days 30 --keyword indonesia --output indonesia.csv
```

- `--days` sets how many days to look back
- `--min-magnitude` sets the smallest magnitude
- `--limit` sets the max number of events to fetch
- `--keyword` keeps only places that contain the word
- `--output` sets the csv file name

## Sample

`sample_output.csv` has 15 real rows from the last 7 days with magnitude 5 or more.

Data comes from USGS. This script only reads the public feed and does not need any key.
