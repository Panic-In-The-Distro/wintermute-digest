# Live desk: the watch list and ledger rules

The WATCH section is only as good as the list behind it. These rules keep it short, fresh and honest, and they are what make the brief usable for months without growing out of control.

## Files
- **`ledger.json`**: durable machine state (shown events, open watches, parked watches, policy). Small on purpose; see `examples/ledger.example.json`.
- **`LIVE.md`**: a whiteboard of what is live right now. **Overwrite it every run. Never append.** History lives in the briefs themselves.
- **`calls/`**: the odds-call log.

## Open watches
1. **Cap of 12.** Fewer is fine; never pad.
2. **Slots 1-9 are core,** ranked by topic priority and then by how active the story is. Only core slots are printed in the brief.
3. **Slots 10-12 are probation.** A story sits there only because it earned the slot as a genuinely ongoing story this run. A story pushed off the core list by something newer is **parked, not demoted.**
4. **Live test (every run, every probation slot).** PASS if a floor outlet ran fresh reporting in the last ~48 hours, **or** the story has a firm dated event within ~7 days. FAIL means drop and park.
5. **Staleness (all slots, core included).** No fresh floor coverage in ~48 hours and nothing dated within ~7 days means STALE: it drops off. Record a short reason.
6. **Full list and a new qualifier:** evict the stalest item (oldest floor coverage, no near dated event), not simply the lowest-ranked one.
7. **Parking.** A dropped item moves to `parked_watches` as `{id, parked_at, verdict, reason, last_floor_coverage, revival_triggers}`. Revival triggers are concrete developments (charges filed, a repeat incident, a court filing) that would make it important again.
8. **Revival check (every run).** Scan parked items for fresh floor coverage, a new dated event, or a trigger. If one fires, restore it by rank and say "back on the watch list".
9. Every open watch carries `slot`, `tier`, `priority`, `last_floor_coverage`, `next_dated_event` and `live_test`. Refresh them each run.

`tools/ledger_tool.py check` applies rule 4 and 5 mechanically; judgment (is this really a new story? which outlet counts?) stays with the AI or you.

## Keeping the ledger bounded
- `last_facts` (events) and `hinge` (watches) hold **only this run's** facts, at most ~400 characters. **Replace them every run. Never append.**
- At most 4 URLs per event.
- Shown events that are not on a watch expire after 7 days, with a hard cap of 120 events (oldest first). Events referenced by an open watch are never pruned.
- Parked watches expire after 14 days.
- Target ledger size: under ~120 KB. `tools/ledger_tool.py prune` applies all of this, writes a `.bak` first and re-validates.
- **Read the digest, not the file:** run `tools/ledger_tool.py digest` and work from that. Open individual entries only when needed. This keeps the AI's context small and its runs cheap.

## Quiet days
Optionally limit mid-day pushes to the one to three biggest stories and hold everything else for the next brief in `held/YYYY-MM-DD.md`. Held items are candidates for the next brief; mark them shown once used.

## Time budget
Set a deadline (for example 45 minutes after the run starts). When it passes, stop researching, publish what you have and note what was cut. Posting is never skipped; quality can bend.
