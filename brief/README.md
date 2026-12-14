# The agent-run brief

A twice-daily intelligence-style brief written by an AI tool from a source pack, with a persistent watch list so each edition builds on the last instead of repeating it.

## How a run works
1. **Gather.** `tools/build_pack.py` pulls your RSS sources into a source pack.
2. **Remember.** `tools/ledger_tool.py digest` prints a compact view of the ledger: open watches, parked watches, recent events.
3. **Write.** `tools/run_brief.py` joins `PROMPT.md` + the digest + the pack and hands it to your AI tool.
4. **Deliver.** The output is saved to `briefs/`. Send it however you like (email, chat, a file).
5. **Maintain.** Apply the ledger update the writer proposes (no automatic applier ships: edit `ledger.json` by hand or ask your AI to, then run `ledger_tool.py validate`), run `ledger_tool.py prune`, overwrite `LIVE.md`, append the day's odds calls to `calls/`.

## Files
| Path | Purpose |
|---|---|
| `PROMPT.md` | The writer's instructions (template). |
| `BRIEF_FORMAT.md` | Sections, voice, odds words. |
| `LIVE_DESK.md` | Watch-list and ledger rules. |
| `SOURCE_PACK.md` | Pack format. |
| `config.example.json` | Sources, floors, topics, slots, AI command. |
| `tools/` | `build_pack.py`, `ledger_tool.py`, `run_brief.py`. |
| `examples/` | A fictional pack, ledger, LIVE.md, calls log and finished brief. |

## Try it without an AI
```bash
cp brief/config.example.json brief/config.json
python brief/tools/run_brief.py --slot 0530 --dry-run
```
This builds a real pack from the example sources and writes the full prompt to `brief/briefs/`. Open it to see exactly what the AI would receive.

## Choose your AI tool
`run_brief.py` runs whatever you set as `agent_command` in `config.json`. The prompt goes to the command's standard input (or replaces a `{prompt}` argument). Examples to adapt; check your tool's own documentation for current flags:

| Tool | Example `agent_command` |
|---|---|
| Claude Code | `["claude", "-p"]` |
| Codex CLI | `["codex", "exec", "-"]` |
| A local model through Ollama | `["ollama", "run", "your-model"]` |
| Anything else | A script of your own that reads stdin and prints the brief |

Any tool that can read a long prompt and, ideally, open links works. The brief gets much better when the tool can fetch the articles it cites; if yours cannot, extend the pack with `read: full` text.

## Make it yours
- **Sources and floors:** edit `sources` and `floor_sources`. Floors are the outlets you trust to confirm a story is real.
- **Topics:** edit `topic_priorities` and the `PROMPT.md` priority line.
- **Length and cadence:** `take_range`, `watch_core_slots`, and the slots (`slots`).
- **Voice:** the voice and odds-word rules live in `PROMPT.md` and `BRIEF_FORMAT.md`.
- **Starting a ledger:** copy `examples/ledger.example.json` to `brief/ledger.json`, delete the fictional entries, keep `watch_policy`.

See [../docs/SCHEDULING.md](../docs/SCHEDULING.md) to run it on a timer.
