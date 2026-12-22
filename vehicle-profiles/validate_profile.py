#!/usr/bin/env python3
"""Validate a vehicle profile and reject unresolved thresholds outside demo profiles."""

import argparse
import json
import sys
from pathlib import Path

import jsonschema
import yaml


def validate(path: Path) -> list[str]:
    schema_path = Path(__file__).with_name("profile.schema.json")
    profile = yaml.safe_load(path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errors = [
        error.message
        for error in jsonschema.Draft202012Validator(schema).iter_errors(profile)
    ]
    if not profile.get("demo", False):
        for component, config in profile.get("components", {}).items():
            for threshold, value in config.get("thresholds", {}).items():
                if value == "TODO_FROM_OEM_MANUAL":
                    errors.append(
                        f"{component}.thresholds.{threshold} is unresolved for a non-demo profile"
                    )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(prog="rd-profile")
    parser.add_argument("validate", choices=["validate"])
    parser.add_argument("profile", type=Path)
    args = parser.parse_args()
    errors = validate(args.profile)
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"VALID: {args.profile}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
