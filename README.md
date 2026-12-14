# Wintermute Digest

Two ways to get a good news briefing from an AI, built to be forked and made your own. Both run on your own computer and read the sources **you** choose.

| | **Email digest** (`digest/`) | **Agent-run brief** (`brief/`) |
|---|---|---|
| What you get | An HTML email of ~20 scored, summarized stories with thumbs up/down | A professional-style brief: takes with odds words, a watch list of forward hinges, a summary last |
| Who writes it | A script calling the Claude API | Any AI tool you can run from a command line |
| Learns from you | Yes, via thumbs feedback | Yes, via a ledger that remembers what you have seen and what you are watching |
| Good for | Skimming many sources quickly | A tight, opinionated, repeatable briefing |

You can use either one, or both.

## Quick start

```bash
git clone <this repo> wintermute-digest && cd wintermute-digest
pip install -r requirements.txt            # Python 3.10+

# Email digest (needs an Anthropic key; Mailgun only to send)
cp config.example.json config.json         # edit your interests and feeds
cp .env.example .env                       # add your keys
python digest/news_digest.py --dry-run     # writes digest_preview.html

# Agent-run brief (no keys needed to try the pipeline)
cp brief/config.example.json brief/config.json
python brief/tools/run_brief.py --slot 0530 --dry-run
```

Then read [digest/README.md](digest/README.md) or [brief/README.md](brief/README.md), and [docs/SCHEDULING.md](docs/SCHEDULING.md) to put either on a timer.

## What to change to make it yours
- **Your interests:** `interest_profile` in `config.json` (digest) and `topic_priorities` in `brief/config.json`.
- **Your sources:** `rss_feeds` (digest) and `sources` (brief). Floors are the outlets you trust to confirm a story.
- **Your voice and format:** `brief/PROMPT.md` and `brief/BRIEF_FORMAT.md`.
- **Your schedule and AI tool:** `docs/SCHEDULING.md` and `agent_command`.
- **Your delivery:** the digest uses Mailgun; the brief just writes a file, so send it by email, chat or push however you like.

## Repository layout
```text
config.example.json     digest settings (feeds, interests, model)
.env.example            digest secrets template
digest/                 email digest script, feedback Apps Script, run helpers
brief/                  agent-run brief: prompt, format, live-desk rules, tools, examples
docs/SCHEDULING.md      Task Scheduler, cron
```

## Safety and privacy
- Secrets live in `.env` (git-ignored). Never commit keys, `config.json`, ledgers, packs or generated briefs.
- The data you send to an AI provider (headlines, summaries, your interest profile and feedback history) is subject to that provider's terms. Do not put anything private in your interest profile.
- All names, companies, places and links in `brief/examples/` are invented.
- Be a good citizen with feeds: keep the cadence modest and follow each site's terms. Paywalled content stays paywalled unless you have an account and the terms allow your use.

## License
MIT. See [LICENSE](LICENSE).
