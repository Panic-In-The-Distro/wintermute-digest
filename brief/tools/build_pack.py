#!/usr/bin/env python3
"""Fetch your RSS sources and write one source pack (a markdown file) for the brief writer.

A source pack is the raw material for one brief: every candidate item from every source,
grouped by section, with links and publish times. The AI edits it into the brief; it is
never published as-is. See ../SOURCE_PACK.md for the format.

Usage:  python build_pack.py --config ../config.json --slot 0530 --out packs/2026-01-15_0530_pack.md
"""
import argparse
import calendar
import datetime as dt
import hashlib
import json
import re
from pathlib import Path

import feedparser


def clean(text, limit):
    text = re.sub(r"<[^>]+>", "", text or "")
    return re.sub(r"\s+", " ", text).strip()[:limit]


def published(entry):
    stamp = entry.get("published_parsed") or entry.get("updated_parsed")
    if not stamp:
        return None
    return dt.datetime.fromtimestamp(calendar.timegm(stamp), dt.timezone.utc)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--slot", default="manual", help="label such as 0530 or 1730")
    parser.add_argument("--since-hours", type=int, help="override config pack_window_hours")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    window = dt.timedelta(hours=args.since_hours or cfg.get("pack_window_hours", 14))
    per_source = int(cfg.get("items_per_source", 12))
    now = dt.datetime.now(dt.timezone.utc)
    seen, sections, total, failed = set(), [], 0, []

    for source in cfg["sources"]:
        try:
            feed = feedparser.parse(source["url"])
            if feed.bozo and not feed.entries:
                raise ValueError(str(feed.bozo_exception))
        except Exception as exc:
            failed.append("{} ({})".format(source["name"], exc))
            continue
        lines = []
        for entry in feed.entries[:per_source]:
            link = (entry.get("link") or "").strip()
            title = clean(entry.get("title"), 200)
            when = published(entry)
            if not link or not title or link in seen or (when and now - when > window):
                continue
            seen.add(link)
            summary = clean(entry.get("summary") or entry.get("description"), 400)
            stamp = when.strftime("%Y-%m-%dT%H:%MZ") if when else "undated"
            lines.append("- **{}**\n  {} | {} | {} | read: headline-only\n  {}".format(title, source["name"], link, stamp, summary))
        if lines:
            tag = " [floor]" if source.get("tier") == "floor" else ""
            sections.append("## {}{}\n\n{}\n".format(source["name"], tag, "\n".join(lines)))
            total += len(lines)

    header = "# SOURCE-PACK v1 · slot={} · generated={} · window={}h\n".format(args.slot, now.strftime("%Y-%m-%dT%H:%MZ"), int(window.total_seconds() // 3600))
    body = header + "\n" + "\n".join(sections)
    if failed:
        body += "\n## FETCH FAILURES\n\n" + "\n".join("- " + f for f in failed) + "\n"
    body += "\n# END SOURCE-PACK · stories={}\n".format(total)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(body + "# SHA256 {}\n".format(digest), encoding="utf-8", newline="\n")
    print("wrote {} ({} items, {} failures)".format(out, total, len(failed)))


if __name__ == "__main__":
    main()
