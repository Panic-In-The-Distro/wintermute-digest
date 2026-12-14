#!/usr/bin/env python3
"""Keep a brief's ledger small and honest.

Commands
  digest    print a compact summary (read this instead of the whole ledger)
  validate  check structure and caps; exit 1 on errors
  check     run the live test / staleness rule on every open watch (report only)
            add --apply to park the stale ones
  prune     apply retention rules, back up, write, re-validate (--dry-run to preview)

Usage:  python ledger_tool.py <command> [--ledger PATH] [--now 2026-01-15T17:00:00+00:00]
"""
import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

MAX_TEXT = 400
MAX_URLS = 4
TARGET_BYTES = 120_000


def parse_ts(value):
    """Parse an ISO date or datetime into an aware UTC datetime (date-only = start of day)."""
    if not value:
        return None
    value = value.replace("Z", "+00:00")
    try:
        parsed = dt.datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def policy(ledger):
    p = ledger.get("watch_policy", {})
    return {
        "max_open": p.get("max_open_watches", 12),
        "core": p.get("core_slots", 9),
        "fresh_hours": p.get("live_test", {}).get("fresh_coverage_hours", 48),
        "event_days": p.get("live_test", {}).get("dated_event_days", 7),
        "max_events": p.get("max_shown_events", 120),
        "event_keep_days": p.get("shown_event_retention_days", 7),
        "parked_days": p.get("parked_retention_days", 14),
    }


def live_test(watch, now, pol):
    """PASS if floor coverage is fresh OR a dated event is near. Otherwise STALE."""
    coverage = parse_ts((watch.get("last_floor_coverage") or {}).get("date"))
    if coverage and now - coverage <= dt.timedelta(hours=pol["fresh_hours"]):
        return True, "fresh floor coverage"
    event = watch.get("next_dated_event") or {}
    when = parse_ts(event.get("date"))
    if when and dt.timedelta(0) <= when - now <= dt.timedelta(days=pol["event_days"]):
        return True, "dated event within {} days".format(pol["event_days"])
    return False, "no fresh floor coverage and nothing dated soon"


def validate(ledger):
    errors, pol = [], policy(ledger)
    watches = ledger.get("open_watches", [])
    if len(watches) > pol["max_open"]:
        errors.append("open_watches has {} entries (max {})".format(len(watches), pol["max_open"]))
    slots = [w.get("slot") for w in watches]
    if slots != sorted(s for s in slots if s is not None) or len(set(slots)) != len(slots):
        errors.append("open_watches slots must be unique and in ascending order")
    for w in watches:
        tier = "core" if (w.get("slot") or 99) <= pol["core"] else "probation"
        if w.get("tier") != tier:
            errors.append("watch {} slot {} should be tier {}".format(w.get("id"), w.get("slot"), tier))
        if len(w.get("hinge", "")) > MAX_TEXT:
            errors.append("watch {} hinge is over {} characters".format(w.get("id"), MAX_TEXT))
    for e in ledger.get("shown_events", []):
        if len(e.get("urls", [])) > MAX_URLS:
            errors.append("event {} has more than {} urls".format(e.get("id"), MAX_URLS))
        if len(e.get("last_facts", "")) > MAX_TEXT:
            errors.append("event {} last_facts is over {} characters".format(e.get("id"), MAX_TEXT))
    if len(ledger.get("shown_events", [])) > pol["max_events"]:
        errors.append("shown_events is over the cap of {}".format(pol["max_events"]))
    return errors


def cmd_digest(ledger, now):
    pol = policy(ledger)
    print("LEDGER DIGEST (updated {})".format(ledger.get("updated_at", "?")))
    print("floors: " + ", ".join(ledger.get("source_floors", [])))
    print("\nOPEN WATCHES ({}/{})".format(len(ledger.get("open_watches", [])), pol["max_open"]))
    for w in ledger.get("open_watches", []):
        ok, why = live_test(w, now, pol)
        nxt = w.get("next_dated_event") or {}
        print("  {:>2} [{}] {} | {}".format(w.get("slot"), w.get("tier"), w.get("id"), w.get("label")))
        print("      hinge: {}".format(w.get("hinge", "")))
        print("      live test: {} ({}){}".format("PASS" if ok else "STALE", why, " | next: {} {}".format(nxt.get("date"), nxt.get("what")) if nxt else ""))
    print("\nPARKED ({})".format(len(ledger.get("parked_watches", []))))
    for p in ledger.get("parked_watches", []):
        print("  {} parked {} | revive on: {}".format(p.get("id"), p.get("parked_at"), "; ".join(p.get("revival_triggers", []))))
    print("\nSHOWN EVENTS ({}): ids only".format(len(ledger.get("shown_events", []))))
    print("  " + ", ".join(e.get("id", "?") for e in ledger.get("shown_events", [])[-40:]))


def cmd_check(ledger, now, apply):
    pol = policy(ledger)
    keep, parked = [], 0
    for w in ledger.get("open_watches", []):
        ok, why = live_test(w, now, pol)
        print("{:>2} {:<28} {} ({})".format(w.get("slot"), w.get("id"), "PASS " if ok else "STALE", why))
        if ok or not apply:
            keep.append(w)
            continue
        parked += 1
        ledger.setdefault("parked_watches", []).append({
            "id": w.get("id"), "parked_at": now.isoformat(), "verdict": "STALE", "reason": why,
            "last_floor_coverage": w.get("last_floor_coverage"), "revival_triggers": w.get("revival_triggers", []),
        })
    if apply:
        # A dropped watch is parked, never demoted: renumber so core slots stay contiguous.
        for number, w in enumerate(keep, start=1):
            w["slot"] = number
            w["tier"] = "core" if number <= pol["core"] else "probation"
        ledger["open_watches"] = keep
        print("parked {} watch(es)".format(parked))
    return ledger


def cmd_prune(ledger, now):
    pol = policy(ledger)
    referenced = {eid for w in ledger.get("open_watches", []) for eid in w.get("event_ids", [])}
    events = ledger.get("shown_events", [])
    cutoff = now - dt.timedelta(days=pol["event_keep_days"])
    kept = [e for e in events if e.get("id") in referenced or (parse_ts(e.get("last_shown_at")) or now) >= cutoff]
    kept.sort(key=lambda e: e.get("last_shown_at", ""))
    while len(kept) > pol["max_events"]:
        victim = next((e for e in kept if e.get("id") not in referenced), None)
        if victim is None:
            break
        kept.remove(victim)
    for e in kept:
        e["urls"] = e.get("urls", [])[:MAX_URLS]
        e["last_facts"] = e.get("last_facts", "")[:MAX_TEXT]
    ledger["shown_events"] = kept
    park_cutoff = now - dt.timedelta(days=pol["parked_days"])
    ledger["parked_watches"] = [p for p in ledger.get("parked_watches", []) if (parse_ts(p.get("parked_at")) or now) >= park_cutoff]
    for w in ledger.get("open_watches", []):
        w["hinge"] = w.get("hinge", "")[:MAX_TEXT]
    ledger["updated_at"] = now.isoformat()
    return ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["digest", "validate", "check", "prune"])
    parser.add_argument("--ledger", default="ledger.json")
    parser.add_argument("--now", help="override the current time (ISO 8601), useful for tests")
    parser.add_argument("--apply", action="store_true", help="with check: park stale watches and write the ledger")
    parser.add_argument("--dry-run", action="store_true", help="with prune: show the result without writing")
    args = parser.parse_args()

    now = parse_ts(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    path = Path(args.ledger)
    ledger = load(path)
    write = False

    if args.command == "digest":
        cmd_digest(ledger, now)
    elif args.command == "check":
        ledger = cmd_check(ledger, now, args.apply)
        write = args.apply
    elif args.command == "prune":
        ledger = cmd_prune(ledger, now)
        write = not args.dry_run

    errors = validate(ledger)
    for error in errors:
        print("ERROR: " + error, file=sys.stderr)
    if write and not errors:
        shutil.copyfile(path, str(path) + ".bak")
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(path)
        size = path.stat().st_size
        print("wrote {} ({} bytes)".format(path, size))
        if size > TARGET_BYTES:
            print("WARNING: ledger is over ~{} KB; tighten retention".format(TARGET_BYTES // 1000), file=sys.stderr)
    elif args.command == "validate" and not errors:
        print("ledger OK")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
