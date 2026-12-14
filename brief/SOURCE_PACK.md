# Source packs

A **source pack** is a plain markdown file that collects everything candidate-worthy from your sources since the last brief. A script gathers it (no AI needed), and the AI edits it into the brief. Splitting gathering from writing makes runs cheaper, repeatable and debuggable: if a story is missing you can open the pack and see whether the source or the editor dropped it.

## Format (v1)
```text
# SOURCE-PACK v1 · slot=<label> · generated=<UTC time> · window=<hours>h

## <Source name> [floor]            <- "[floor]" marks floor outlets
- **<title>**
  <source> | <url> | <published UTC or "undated"> | read: <full|headline-only>
  <summary, up to 400 characters>

## FETCH FAILURES                    <- only if some feeds failed
- <source> (<error>)

# END SOURCE-PACK · stories=<N>
# SHA256 <hex digest of everything above this line>
```

- The `END` line with the story count and the hash let a receiver check the file arrived whole.
- `read: full` means the pack includes the article text; `headline-only` means only the RSS summary. The writer must treat headline-only items under the "never write from a headline alone" rule.
- A pack is **never published**. It is an input.

## Building one
```bash
python brief/tools/build_pack.py --config brief/config.json --slot 0530 --out brief/packs/2026-01-15_0530_pack.md
```

`build_pack.py` reads `sources` from the config (name, url, tier `floor` or `secondary`), keeps items inside `pack_window_hours`, removes duplicate links, and writes the file.

## Extending it
- Add a source type (an API, a newsletter inbox, a scraper) by appending sections in the same format.
- Paywalled sources: fetch full text only with an account you pay for and through the outlet's own terms; otherwise leave them headline-only and let the writer find other coverage.
- Social posts or chat channels make good **leads** but poor citations. If you add them, mark them "lead only" and require confirmation from a floor outlet before they appear in a take.
