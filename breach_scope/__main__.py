import argparse
import json
import sys
from pathlib import Path

from .clock import deadlines, parse_day, parse_time
from .scope import scope


def main():
    parser = argparse.ArgumentParser(prog="breach_scope")
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("scope", help="what could be reached, and what to revoke")
    one.add_argument("inventory")
    one.add_argument("--compromised", required=True, help="a system, integration or credential name")
    two = commands.add_parser("clock", help="first reporting deadlines")
    two.add_argument("--aware", required=True, help="when you knew, with time zone")
    two.add_argument("--material", help="when the incident was judged material (US listed companies)")
    two.add_argument("--holiday", action="append", default=[], help="a non-business day. Repeat as needed")
    args = parser.parse_args()
    try:
        if args.command == "clock":
            print("Planning aid only. Counsel decides which rules apply.")
            rows = deadlines(parse_time(args.aware), parse_time(args.material) if args.material else None,
                             [parse_day(day) for day in args.holiday])
            for law, what, when in rows:
                print(f"  {law:<6} {what:<30} {when}")
            return 0
        result = scope(json.loads(Path(args.inventory).read_text(encoding="utf-8")), args.compromised)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"error: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print("Could be reached (worst case):")
    for name, platform, data, hops in result["systems"]:
        print(f"  {hops} hops  {name} ({platform}): {data} data")
    print("Revoke in this order:")
    for number, (name, auth, credential, target) in enumerate(result["revoke"], 1):
        print(f"  {number}. {name}: {auth}{f' {credential}' if credential else ''} into {target}")
    if result["no_logs"]:
        print(f"No logs, so assume the worst: {', '.join(result['no_logs'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
