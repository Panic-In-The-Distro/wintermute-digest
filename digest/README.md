# The email digest

A twice-daily HTML email: about 300 articles from your RSS feeds (and optionally the Guardian API) are scored by Claude against **your** interest profile, the best ~20 are picked and summarized, and the result is mailed through Mailgun. Optional thumbs up/down buttons feed back into the next run.

## Setup
1. `pip install -r ../requirements.txt` (Python 3.10+).
2. `cp ../config.example.json ../config.json` and edit your **interest profile**, **feeds**, **reserved source** (a source guaranteed one slot, or `""`) and **story count**.
3. `cp ../.env.example ../.env` and fill in your keys:
   - **Anthropic API key** (console.anthropic.com). Roughly $0.30-0.50 a day with a small model at two runs a day.
   - **Mailgun**: sign up (free tier), use the sandbox domain, add your address under Authorized Recipients, copy the API key and domain.
   - **Guardian API key** (optional, free).
4. Preview without sending: `python news_digest.py --dry-run` writes `digest_preview.html` in the repo root.
5. Send for real: `python news_digest.py`.
6. Schedule it: see [../docs/SCHEDULING.md](../docs/SCHEDULING.md).

## How stories are chosen
1. Fetch up to 12 items per feed (plus Guardian sections), de-duplicate by title.
2. Claude scores each article for relevance, quality, sensationalism, political lean and category, and writes a 4-5 sentence summary. Your feedback history is part of the prompt.
3. Combined score = relevance 55% + quality 35% - sensationalism 10%. Low-quality or sensational items are filtered out.
4. Buckets: one **reserved-source** slot, then **Your Picks** (best score, one per source), **On the Radar** (more sources) and **Wildcard** (serendipity).
5. The HTML email is built and sent.

## Feedback loop (optional)
1. Create a Google Sheet with a tab named `feedback` and headers: `timestamp, article_id, rating, source, category, title, source_bias_score, bucket`.
2. `File > Share > Publish to web`: publish the `feedback` tab as CSV. That URL is `FEEDBACK_CSV_URL`.
3. Paste `feedback_logger.gs` into Extensions > Apps Script, set your spreadsheet id, deploy as a Web app (Execute as: Me, access: Anyone). That URL is `FEEDBACK_WEBHOOK_URL`.
4. Put both in `.env`.

Each run turns recent ratings into per-source and per-topic affinities (recent clicks weigh more) and passes them to the scoring prompt. Note that the webhook is open to anyone who has the URL and the CSV is public to anyone with its link: keep both URLs private and never put anything sensitive in the sheet.

## Notes
- The source-bias numbers in `config.example.json` are subjective placeholders. Replace or delete them.
- Cost and rate limits depend on your accounts; check each provider's current pricing.
- Respect each site's terms of use for the feeds you add.
