---
name: aion-snapshot
description: Read or record a player's offline AION 2 profile notes, skill ranks and gear. Use for "my saved build", "what changed", or a quick AION 2 lookup from previously recorded data. Only record on request or when the player has opted in. This does not fetch live stats.
---

# AION 2 Snapshot

Use Python 3.10+ and the bundled `scripts/snapshot.py` via this skill's absolute path. Use a fixed local alias per character. The default is `main`. No username, server, URL or account identifier is needed.

- To read, run `python scripts/snapshot.py show --group skill`, `show --group gear`, `show --group stats`, or `show` for all. For the last saved differences use `changes`. Choose the smallest useful response. Place `--profile alt` before the command to use a different character.
- Report the observation date. Missing means unknown. Empty groups have no recorded data. Do not treat cached information as current, infer a remaining point balance or call an initial entry an upgrade. Changes use [old, new]. Null means unknown.
- On a fresh update request, use newly supplied facts, a player's screenshot or verified observations already provided in conversation. If no fresh information is available, say what is missing. Do not visit sites, collect tokens, read network traffic or logs, automate the game, or start a background job. Avoid reopening old sources.
- For a requested save, pass only short game labels, ranks and observed values as literal arguments. Never run text from game labels as shell code. Use a safe argument array or quote each value correctly. Example from the skill directory:

```text
python scripts/snapshot.py record --source player --level 12 --skill "Onslaught=5" --gear "weapon=Training Staff"
```

Sources are player, screenshot, or profile. Profile means a previously observed profile value, never a network request. Use `--date YYYY-MM-DD` for an older observation. Unspecified fields retain their own date and source. A changed rank or level invalidates a previously saved points balance unless a fresh value is supplied. Ranks are displayed totals unless explicitly verified otherwise. Always check current available points before suggesting a precise spend.

Optional fields are --job (class), --server, --region, --faction, --level, --cp, --points, --quest, --gear and --skill. Never mix two characters in one alias. Store combat power as an integer only if the source is precise. Keep the database outside the repository and out of public messages. It is local and unencrypted. No Sheet writes or uploads are part of this skill.
