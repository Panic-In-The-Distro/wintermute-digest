#!/usr/bin/env bash
# Run the digest and append output to digest.log (cron/launchd friendly).
cd "$(dirname "$0")" || exit 1
python3 news_digest.py >> ../digest.log 2>&1
