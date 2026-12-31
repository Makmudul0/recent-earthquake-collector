#!/usr/bin/env python3
"""Collect recent earthquakes from the public USGS feed and save csv."""

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
FIELDS = [
    "id",
    "time_utc",
    "magnitude",
    "place",
    "depth_km",
    "latitude",
    "longitude",
    "tsunami",
    "url",
]


def fetch_json(url, tries=3):
    # small retry because public feeds drop sometimes
    last_error = None
    for attempt in range(tries):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "recent-earthquake-collector/1.0"}
            )
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            last_error = error
            if attempt + 1 < tries:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"could not fetch data: {last_error}")


def build_url(days, min_magnitude, limit):
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    params = {
        "format": "geojson",
        "starttime": start.strftime("%Y-%m-%dT%H:%M:%S"),
        "endtime": end.strftime("%Y-%m-%dT%H:%M:%S"),
        "minmagnitude": min_magnitude,
        "orderby": "time",
        "limit": limit,
    }
    return API_URL + "?" + urllib.parse.urlencode(params)


def clean_rows(data, keyword=""):
    rows = []
    seen = set()
    keyword = keyword.strip().lower()
    for feature in data.get("features", []):
        event_id = feature.get("id", "")
        if not event_id or event_id in seen:
            continue
        props = feature.get("properties") or {}
        place = (props.get("place") or "").strip()
        if keyword and keyword not in place.lower():
            continue
        coords = (feature.get("geometry") or {}).get("coordinates") or []
        longitude = coords[0] if len(coords) > 0 else ""
        latitude = coords[1] if len(coords) > 1 else ""
        depth = coords[2] if len(coords) > 2 else ""
        event_time = datetime.fromtimestamp(
            props["time"] / 1000, tz=timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S")
        seen.add(event_id)
        rows.append(
            {
                "id": event_id,
                "time_utc": event_time,
                "magnitude": props.get("mag"),
                "place": place,
                "depth_km": depth,
                "latitude": latitude,
                "longitude": longitude,
                "tsunami": props.get("tsunami", 0),
                "url": props.get("url", ""),
            }
        )
    rows.sort(key=lambda row: row["time_utc"], reverse=True)
    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Save recent earthquakes from USGS to a csv file"
    )
    parser.add_argument("--days", type=int, default=7, help="days to look back")
    parser.add_argument(
        "--min-magnitude", type=float, default=4.5, help="smallest magnitude"
    )
    parser.add_argument("--limit", type=int, default=100, help="max events to fetch")
    parser.add_argument("--keyword", default="", help="only places with this word")
    parser.add_argument("--output", default="earthquakes.csv", help="csv file name")
    args = parser.parse_args()

    if not 1 <= args.days <= 365:
        parser.error("--days must be between 1 and 365")
    if not 1 <= args.limit <= 20000:
        parser.error("--limit must be between 1 and 20000")
    if not -2 <= args.min_magnitude <= 10:
        parser.error("--min-magnitude must be between -2 and 10")

    try:
        data = fetch_json(build_url(args.days, args.min_magnitude, args.limit))
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1

    rows = clean_rows(data, args.keyword)
    with open(args.output, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"saved {len(rows)} rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
