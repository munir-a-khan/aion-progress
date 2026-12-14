"""One AION 2 Global profile check, using the nuriland/aion2-api request format."""
import argparse
from datetime import datetime, timezone
from http.client import HTTPSConnection, HTTPException
import json
import re
import sqlite3
import sys
from urllib.parse import unquote, urlencode

import snapshot

HOST = "aion2.plaync.com"
PROFILE = re.compile(r"https://aion2\.plaync\.com/en-us/characters/([1-9]\d{0,7})/([A-Za-z0-9_-]{1,256}(?:=|%3[Dd]){0,2})\?region=(nae|naw|eu|sa|asia|as|la)")
SHARDS = {"sa": "la", "asia": "as"}
REGIONS = {"naw": "North America - West", "nae": "North America - East",
           "eu": "Europe", "la": "South America", "as": "Asia"}
SLOTS = {"mainhand": "weapon", "offhand": "guard", "subhand": "guard",
         "head": "helm", "shoulder": "shoulders", "torso": "chest", "foot": "boots",
         "feet": "boots", "hand": "hands", "leg": "legs", "back": "cloak",
         "waist": "belt", "upperbody": "chest", "lowerbody": "legs",
         "pants": "legs", "helmet": "helm", "gloves": "hands", "cape": "cloak"}
MAX_BODY = 2_000_000


def target(url):
    m = PROFILE.fullmatch(url) if isinstance(url, str) else None
    if not m:
        raise ValueError("Use an English Global Character Info link with ?region=…")
    server, char, shard = m.groups()
    return dict(serverId=int(server), characterId=unquote(char),
                region=SHARDS.get(shard, shard), lang="en-US")


def get_json(route, query):
    # Fixed destination, system CA validation, no login, redirects or retry.
    conn = HTTPSConnection(HOST, timeout=12)
    try:
        conn.request("GET", "/api/character/" + route + "?" + urlencode(query),
                     headers={"Accept": "application/json", "User-Agent": "AionProgress/1.0"})
        with conn.getresponse() as res:
            if res.status != 200:
                raise ValueError(f"{route} returned HTTP {res.status}. No retry.")
            body = res.read(MAX_BODY + 1)
            if len(body) > MAX_BODY or not body.lstrip().startswith(b"{"):
                raise ValueError(f"Unexpected {route} response.")
            return json.loads(body)
    finally:
        conn.close()


def label(value):
    if not isinstance(value, str) or "=" in value:
        raise ValueError("Missing or invalid game label.")
    return snapshot.clean(value, 48)


def identity(data, query, cfg):
    p = data["profile"]
    if (unquote(p["characterId"]) != query["characterId"]
            or int(p["serverId"]) != query["serverId"]):
        raise ValueError("Character or server ID mismatch.")
    result = dict(name=label(p["characterName"]), job=label(p["className"]),
                  level=snapshot.number(str(p["characterLevel"]), 1, 999),
                  cp=snapshot.number(str(p["combatPower"]), 1, 999999999),
                  faction=label(p.get("raceName") or {1: "Elyos", 2: "Asmodian"}[p["raceId"]]),
                  region=REGIONS[query["region"]], server=label(p["serverName"]))
    for key in ("name", "server", "region", "faction"):
        if key in cfg and result[key].casefold() != cfg[key].casefold():
            raise ValueError(f"Mismatched {key}. Check your profile link.")
    return result


def equipment(data):
    gear, skills = {}, {}
    rows = data["equipment"]["equipmentList"]
    ranks = data["skill"]["skillList"]
    if not isinstance(rows, (list, type(None))) or not isinstance(ranks, list) or not ranks:
        raise ValueError("Missing equipment or skills.")
    for row in rows or []:
        raw = label(row["slotPosName"]).casefold()
        key = SLOTS.get(raw, raw)
        if key in gear:
            raise ValueError("Duplicate equipment slot.")
        plus = snapshot.number(str(row["enchantLevel"]), 0, 999)
        gear[key] = f"+{plus} " + label(row["name"])
        if row.get("exceedLevel"):
            gear[key] += " (exceed " + str(snapshot.number(str(row["exceedLevel"]), 1, 999)) + ")"
    wing = (data.get("petwing") or {}).get("wing")
    if wing:
        gear["wings"] = label(wing["name"])
        if wing.get("enchantLevel"):
            gear["wings"] = "+" + str(snapshot.number(str(wing["enchantLevel"]), 1, 999)) + " " + gear["wings"]
    for row in ranks:
        if row.get("acquired") not in (True, 1) or not row.get("skillLevel"):
            continue
        key = label(row["name"]).replace("’", "'").casefold()
        rank = snapshot.number(str(row["skillLevel"]), 1, 999)
        if key in skills and rank != skills[key]:
            raise ValueError("Conflicting skill ranks.")
        skills[key] = rank
    if not skills:
        raise ValueError("No learned skills returned.")
    return gear, skills


def check(cfg, stats_only=False, preview=False):
    query = target(cfg["url"])
    alias = cfg.get("alias", "main")
    if not isinstance(alias, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,24}", alias):
        raise ValueError("Invalid profile alias.")
    info = identity(get_json("info", query), query, cfg)
    gear, skills = ({}, {}) if stats_only else equipment(get_json("equipment", query))
    now = datetime.now(timezone.utc)
    result = dict(checked=now.isoformat(timespec="seconds"), **info,
                  gear_count=None if stats_only else len(gear),
                  skill_count=None if stats_only else len(skills))
    if preview:
        return dict(result, preview=True, gear=gear, skills=skills)
    return dict(result, changes=record(alias, info, gear, skills, now))


def record(alias, info, gear, skills, now):
    args = argparse.Namespace(action="record", profile=alias, source="profile",
        date=now.astimezone().date().isoformat(), level=str(info["level"]), cp=str(info["cp"]),
        server=info["server"], region=info["region"], faction=info["faction"], job=info["job"],
        points=None, quest=None, gear=[f"{k}={v}" for k,v in gear.items()],
        skill=[f"{k}={v}" for k,v in skills.items()])
    return snapshot.run(args, snapshot.store_path())["changes"]


def display(result):
    print(f"{result['name']}  /  {result['server']}  /  {result['job']}")
    print(f"Level {result['level']}   |   {result['cp']:,} combat power")
    if result["gear_count"] is not None:
        print(f"{result['gear_count']} gear entries   |   {result['skill_count']} learned skills")
    print()
    if not result["changes"]:
        print("No changes in the checked fields.")
    for key, (old, new) in result["changes"].items():
        before = str(old) + " -> " if old is not None else ""
        print(f"{key.replace('.', ' / ').title()}: {before}{new if new is not None else 'unknown'}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--setup", action="store_true", help="Set a local public profile URL once and exit")
    p.add_argument("--stats-only", action="store_true", help="Use just the profile request")
    p.add_argument("--preview", action="store_true", help="Show all returned fields without saving")
    p.add_argument("--human", action="store_true", help="Print a readable change summary")
    a = p.parse_args()
    path = snapshot.store_path().with_name("character.local.json")
    try:
        if a.setup:
            url = input("Paste your Global Character Info URL: ").strip()
            target(url)
            alias = input("Local alias [main]: ").strip().lower() or "main"
            if not re.fullmatch(r"[a-z0-9_-]{1,24}", alias):
                raise ValueError("Invalid profile alias.")
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with path.open("x", encoding="utf-8") as f:
                json.dump({"url": url, "alias": alias}, f)
            print("Configured. Run check_once.py to check once.")
            return 0
        if not path.is_file():
            raise ValueError("Run check_once.py --setup first.")
        cfg = json.loads(path.read_text(encoding="utf-8-sig"))
        result = check(cfg, a.stats_only, a.preview)
        if a.human and not a.preview:
            display(result)
        else:
            print(json.dumps(result, separators=(",", ":")))
        return 0
    except FileExistsError:
        message = f"Already configured. Edit {path} to switch profiles. Use a separate alias."
    except (KeyError, TypeError, AttributeError, UnicodeError, json.JSONDecodeError, RecursionError):
        message = "Unexpected profile settings or data format."
    except (OSError, HTTPException, sqlite3.Error, EOFError) as error:
        message = type(error).__name__ + ". Check your connection and local storage."
    except ValueError as error:
        message = str(error)
    print(json.dumps({"error": message, "saved": False}), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
