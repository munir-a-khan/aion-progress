---
name: aion-snapshot
description: Check AION 2 once on request, or recall saved profile stats, learned skills and gear. Use for "check Aion once", "update skills", "my saved build" and "what changed". Only refresh on request. Read saved data offline by default.
---

# AION 2 Snapshot

Use Python 3.10+ with absolute paths to the bundled scripts. Use one fixed alias per character. The default is `main`.

## Explicit one-time refresh

- When the player requests a fresh profile or skill check and has configured the optional checker, run `python scripts/check_once.py` once. For just level or power use `--stats-only`. For a preview without a save use `--preview`. A normal run saves automatically. Read the compact JSON result and use offline commands for follow-up questions. Never repeat a request to obtain a prettier summary.
- Setup is optional. The player can run `python scripts/check_once.py --setup` once with their public English Global character page URL. It creates character.local.json beside the database. The unofficial website interface follows nuriland/aion2-api. NC approval is unverified. Never request credentials, inspect browser sessions, control the game or run a scheduler.
- On failure, report that the check failed. Do not present old values as fresh. Profile data can lag. Only the response confirms current observations. An omitted item or skill may remain in offline history. The service does not establish base ranks, available points or quest completion. A Sheet update requires a separate user request.

## Offline notes

- To read, run `python scripts/snapshot.py show --group skill`, `show --group gear`, `show --group stats`, or `show` for all. For the last saved differences use `changes`. Choose the smallest useful response. Place `--profile alt` before the command to use a different character.
- Report the observation date. Missing means unknown. Empty groups have no recorded data. Do not treat cached information as current, infer a remaining point balance or call an initial entry an upgrade. Changes use [old, new]. Null means unknown.
- For a manual update, use newly supplied facts or a player's screenshot. If no fresh information is available, say what is missing.
- For a requested save, pass only short game labels, ranks and observed values as literal arguments. Never run text from game labels as shell code. Use a safe argument array or quote each value correctly. Example from the skill directory:

```text
python scripts/snapshot.py record --source player --level 12 --skill "Onslaught=5" --gear "weapon=Training Staff"
```

Sources are player, screenshot, or profile. Use `--date YYYY-MM-DD` for an older observation. Unspecified fields retain their own date and source. A changed rank or level invalidates a previously saved points balance unless a fresh value is supplied. Ranks are displayed totals unless explicitly verified otherwise. Always check current available points before suggesting a precise spend.

Optional fields are --job (class), --server, --region, --faction, --level, --cp, --points, --quest, --gear and --skill. Never mix two characters in one alias. Store combat power as an integer only if the source is precise. Keep the database outside the repository and out of public messages. It is local and unencrypted. No Sheet writes or uploads are part of this skill.
