#!/usr/bin/env python3
"""Build a pack, assemble the brief prompt, and hand it to the AI tool you configured.

  python run_brief.py --slot 0530              # full run
  python run_brief.py --slot 0530 --dry-run    # build pack + prompt only, skip the AI call

Everything is configured in ../config.json (copy ../config.example.json).
The finished brief is saved to briefs/<date>_<slot>.md next to the config file.
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIEF_DIR = HERE.parent


def render(template, cfg):
    marker = "\n---\n"
    if marker in template:
        template = template.split(marker, 1)[1]
    values = {
        "READER_NAME": cfg.get("reader_name", "the reader"),
        "TIMEZONE": cfg.get("timezone", "UTC"),
        "FLOOR_SOURCES": ", ".join(cfg.get("floor_sources", [])),
        "TOPIC_PRIORITIES": "; ".join("{} = {}".format(k, v) for k, v in cfg.get("topic_priorities", {}).items()),
        "TAKE_MIN": str(cfg.get("take_range", [6, 10])[0]),
        "TAKE_MAX": str(cfg.get("take_range", [6, 10])[1]),
        "WATCH_SLOTS": str(cfg.get("watch_core_slots", 9)),
    }
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    return template


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(BRIEF_DIR / "config.json"))
    parser.add_argument("--slot", required=True, help="a label from config 'slots', e.g. 0530")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    config_path = Path(args.config)
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    base = config_path.parent
    today = dt.date.today().isoformat()
    edition = cfg.get("slots", {}).get(args.slot, "brief")
    pack_path = base / "packs" / "{}_{}_pack.md".format(today, args.slot)
    ledger_path = base / cfg.get("ledger", "ledger.json")

    subprocess.run([sys.executable, str(HERE / "build_pack.py"), "--config", str(config_path), "--slot", args.slot, "--out", str(pack_path)], check=True)

    parts = [render((BRIEF_DIR / "PROMPT.md").read_text(encoding="utf-8"), cfg),
             "\n\n---\n\n# Inputs for this run\n\nEdition: {} ({})\nDate: {}\n".format(edition, args.slot, today)]
    if ledger_path.exists():
        digest = subprocess.run([sys.executable, str(HERE / "ledger_tool.py"), "digest", "--ledger", str(ledger_path)], capture_output=True, text=True, check=True)
        parts.append("\n## Ledger digest\n\n" + digest.stdout)
    parts.append("\n## Source pack\n\n" + pack_path.read_text(encoding="utf-8"))
    prompt = "".join(parts)

    out_dir = base / "briefs"
    out_dir.mkdir(exist_ok=True)
    prompt_file = out_dir / "{}_{}.prompt.md".format(today, args.slot)
    prompt_file.write_text(prompt, encoding="utf-8", newline="\n")
    if args.dry_run:
        print("dry run: prompt written to {} ({} chars)".format(prompt_file, len(prompt)))
        return

    command = cfg.get("agent_command")
    if not command:
        sys.exit("Set agent_command in config.json (see README, 'Choose your AI tool').")
    use_arg = any("{prompt}" in part for part in command)
    argv = [part.replace("{prompt}", prompt) for part in command]
    result = subprocess.run(argv, input=None if use_arg else prompt, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        sys.exit("agent command failed ({}):\n{}".format(result.returncode, result.stderr))
    out_file = out_dir / "{}_{}.md".format(today, args.slot)
    out_file.write_text(result.stdout, encoding="utf-8", newline="\n")
    print("brief saved to {}".format(out_file))


if __name__ == "__main__":
    main()
