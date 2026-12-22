#!/usr/bin/env python3
"""Run a deterministic demo scenario against the local API."""

import argparse
import json
import urllib.request

SCENARIOS = [
    "healthy",
    "slow_tyre_leak",
    "worn_front_pad",
    "critical_rear_pad",
    "weak_battery",
    "sensor_dropout",
    "stale_gateway",
    "phone_drop_false_positive",
    "speed_bump_false_positive",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=SCENARIOS)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--api", default="http://localhost:8000")
    parser.add_argument("--ingest", action="store_true", help="persist envelopes via /v1/signals")
    args = parser.parse_args()
    request = urllib.request.Request(
        f"{args.api}/v1/simulator/scenarios",
        data=json.dumps({"scenario": args.scenario, "seed": args.seed}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        result = json.load(response)
    if args.ingest:
        ingest_request = urllib.request.Request(
            f"{args.api}/v1/signals",
            data=json.dumps({"readings": result["readings"]}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(ingest_request, timeout=5) as response:
            result["ingestion"] = json.load(response)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
