![AION 2 Progress — a Codex skill for tracking quests in Google Sheets](docs/banner.svg)

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> &nbsp; · &nbsp;
  <a href="#check-your-character-once">Python profile check</a> &nbsp; · &nbsp;
  <a href="#offline-snapshot">Offline snapshot</a> &nbsp; · &nbsp;
  <a href="#chanter-coach">Chanter coach</a> &nbsp; · &nbsp;
  <a href="#example-update">Example update</a> &nbsp; · &nbsp;
  <a href="#what-stays-private">Privacy</a> &nbsp; · &nbsp;
  <a href="skills/aion-progress/SKILL.md">Read the skill</a>
</p>

Say **“Update my Aion spreadsheet”** with your quest visible. Codex matches the current Episode, records the objective in Google Sheets and highlights the row where you left off. You can also attach a cropped screenshot or type your progress.

| Pick a skill | What you get | What you need |
| :--- | :--- | :--- |
| [Quest tracker](skills/aion-progress/SKILL.md) | A checklist with your current Episode highlighted | Google Sheets and a quest title or screenshot |
| [Chanter coach](skills/aion-chanter/SKILL.md) | A point budget, one combo and the next upgrade | A cropped Skills panel or typed ranks |
| [One-time check](#check-your-character-once) | Save level, power, gear and learned ranks, then see changes | Python 3.10+ and a public Global profile |
| [Offline snapshot](skills/aion-snapshot/SKILL.md) | Recall your last build or show only changes | Python 3.10+ and your own observations |

## Check your character once

**No AI account or model required.** [Download the ZIP](https://github.com/munir-a-khan/aion-progress/archive/refs/heads/main.zip), extract it and open `skills/aion-snapshot`. On Windows, install [Python 3.10+](https://www.python.org/downloads/) with Python on PATH and double-click **Check-Aion.cmd**. The first run asks for the English [Global Character Info](https://aion2.plaync.com/en-us/characters/index) link to your character. Copy the address after choosing your character. Press Enter for the default local profile name. Next time, just double-click.

From a terminal in that folder, these commands work across platforms.

```sh
python scripts/check_once.py --setup
python scripts/check_once.py
python scripts/snapshot.py show --group skill
```

| Command option | What happens |
| :--- | :--- |
| No flags | One profile request and one equipment request, then a local save and a compact JSON summary |
| `--human` | The same check with a readable list of changes |
| `--stats-only` | One request for basic stats only |
| `--preview` | Print parsed values without saving |

The script exits after one run. A failed check leaves the previous snapshot intact. A changed or missing skill can reflect gear or a loadout change. History retains the last known value for fields omitted from later responses. Use preview for the current response alone. Quest objectives, unspent points and Google Sheets writes are outside this command.

This optional Python implementation follows [nuriland/aion2-api](https://github.com/nuriland/aion2-api) ([MIT notice](skills/aion-snapshot/NOTICE-nuriland.txt)). The website interface is unofficial and may change or lag behind the game. NC authorization is unverified. Review [NC’s service terms](https://www.plaync.com/policy/service/game_en) before use. It sends the public character and server identifiers to NC without a login, browser cookies or game access. Keep `character.local.json` and the local database private.

## Offline snapshot

**Save your build once. Ask what changed without reopening the armory.** This optional skill keeps dated notes for each character. A skill-only lookup returns a short list of ranks, so Codex can skip rereading full screenshots on repeat questions.

Install in Codex, then start a new chat.

```text
$skill-installer install https://github.com/munir-a-khan/aion-progress/tree/main/skills/aion-snapshot
```

1. **Save** — “Use $aion-snapshot to record level 12, Onslaught 5 and Dark Crush 4.”
2. **Update** — “I reached 13 and raised Dark Crush to 5. Save that change.”
3. **Compare** — “What changed since the previous save?”

| Field | Before | After |
| :--- | ---: | ---: |
| Character level | 12 | 13 |
| Dark Crush | 4 | 5 |

Saved lookups work offline. To refresh, ask “Check Aion once” after configuring the optional script, or supply new values or a fresh cropped screenshot. A changed level or skill rank clears the previous unspent point count unless you record a new one.

<details>
<summary>Run locally without Codex</summary>

From the repository root, run these commands with Python 3.10 or newer. No packages or API keys are required.

```sh
python skills/aion-snapshot/scripts/snapshot.py record --source player --level 12 --skill "Onslaught=5" --skill "Dark Crush=4"
python skills/aion-snapshot/scripts/snapshot.py record --source player --level 13 --skill "Dark Crush=5"
python skills/aion-snapshot/scripts/snapshot.py show --group skill
python skills/aion-snapshot/scripts/snapshot.py changes
```

Use `show` for all saved fields or select `stats`, `skill` or `gear` with `--group`. Add `--profile alt` before the command for a separate character. Each change is a pair of previous and new values. A missing value is unknown.

The script stores unencrypted history in `%LOCALAPPDATA%\AionProgress\profiles.sqlite3` on Windows or `$XDG_DATA_HOME/AionProgress/profiles.sqlite3` elsewhere, defaulting to `~/.local/share/AionProgress/profiles.sqlite3`. Keep it private. Removing this file clears all local profiles and history. The script never connects to NC, reads browser sessions or accesses the game. When you use Codex, the requested output becomes part of the conversation.

</details>

## Quick start

You’ll need Codex with the Google Drive connector and permission to edit Google Sheets. Reading a live game window also requires Computer Use on Windows. A quest crop works without desktop access.

**1. Install the skill** by pasting this into Codex.

```text
$skill-installer install https://github.com/munir-a-khan/aion-progress/tree/main/skills/aion-progress
```

**2. Create a private tracker** in a new chat. Choose your faction. If you already have a [compatible tracker](skills/aion-progress/references/setup.md), give Codex its link instead.

```text
Use $aion-progress to create my Elyos tracker in Google Sheets.
```

**3. Try a preview** with the quest visible or a screenshot attached.

```text
Preview my AION 2 progress. Show what would change without editing the sheet.
```

**4. Save your progress** when the match looks right.

```text
Update my Aion spreadsheet.
```

## Chanter coach

Install this standalone skill if you play a Chanter. It works without Google Drive or game access.

```text
$skill-installer install https://github.com/munir-a-khan/aion-progress/tree/main/skills/aion-chanter
```

Open a new chat. Attach a crop of **K → Mastery**, or describe your base ranks and points.

> Use $aion-chanter. I’m level 7 with two points, Dark Crush 2 and Onslaught 3. What do I buy and how do I practice?

| Suggested upgrade | Cost | Left |
| :--- | ---: | ---: |
| Dark Crush 2 → 3 | 1 | 1 |
| Onslaught 3 → 4 | 1 | 0 |

Try **Impactful Crush → Dark Crush** within two seconds. If the follow-up stays gray, wait for its own cooldown before starting again.

The coach includes a [rank-cost calculator](skills/aion-chanter/scripts/points.py) and [sourced upgrade notes](skills/aion-chanter/references/choices.md). The calculator checks the point budget. Confirm level requirements and equipped bonuses in the game before spending.

## Example update

> **Withered Tree Daminu** · Clione Lake<br>
> Destroy Balaur Watchstones **1/3** · Defeat nearby Draconutes **2/4**

| Status | Level | Episode | Area or NPC |
| :--- | :---: | :--- | :--- |
| 🟢 Complete | 3 | Lost Supplies | Poeta · Supply Soldier Arisel |
| 🟡 **Current** | **4** | **Withered Tree Daminu** | **Poeta · Nania** |
| ⚪ Upcoming | 5 | The Power in the Lake | Poeta · Daminu |

The current quest stays unchecked. The skill can mark verified story prerequisites and reports which completions it inferred. Optional quests and Ascension steps need separate evidence. If two Episodes share a name, Codex checks the NPC and surrounding quests before updating.

## Included routes

| Global route | Episodes | Ascension | Optional | Total rows |
| :--- | ---: | ---: | ---: | ---: |
| [Elyos](skills/aion-progress/references/elyos.tsv) | 89 | 4 | 12 | 105 |
| [Asmodian](skills/aion-progress/references/asmodian.tsv) | 88 | 4 | 12 | 104 |

The starter lists cover levels 1–45 and selected detours. Quest order, names and NPC references are based on the [AION 2 Tools leveling path](https://aion2.tools/tools/leveling-path). Game updates and localization can change names. If a match fails, share the full quest title and objective.

## What stays private

- **Your tracker** lives in your own Google Drive. Keep personal links and screenshots out of GitHub issues.
- **Your screen** is read on demand. A live check sends one game-window image to Codex for interpretation. Attach a crop instead if you want to exclude chat or other HUD elements.
- **Your game** receives no input. The skill has no background process, client hooks, memory reader or packet capture. Only quest details and progress go into the tracker.

This is an independent community project. It has no official endorsement from NCSOFT. Review the [AION 2 Global rules](https://www.plaync.com/policy/operation/aion2global/en) before using third-party tools.
