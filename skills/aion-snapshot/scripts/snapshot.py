"""Offline, per-character AION 2 notes. Python 3.10+, standard library only."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

LABELS = ("quest", "server", "region", "faction", "job")
STATS = ("level", "cp", "points") + LABELS


def store_path():
    base = os.environ.get("LOCALAPPDATA" if os.name == "nt" else "XDG_DATA_HOME")
    return (Path(base) if base else Path.home() / ".local" / "share") / "AionProgress" / "profiles.sqlite3"


def clean(value, limit=75):
    value = " ".join(value.split())
    if (not value or len(value) > limit or not value.isprintable()
            or re.search(r"(?i)https?://|bearer |cookie|token[=:]|password|sessionid|@|[A-Za-z0-9_-]{32}", value)):
        raise ValueError("Use short game labels only. Exclude links and account data.")
    return value


def number(value, low, high):
    if not re.fullmatch(r"[0-9]{1,10}", value) or not low <= int(value) <= high:
        raise ValueError(f"Expected an integer from {low} to {high}.")
    return int(value)


def fields(args):
    values = {}
    for key in STATS:
        value = getattr(args, key)
        if value is not None:
            values[key] = clean(value, 120 if key == "quest" else 48) if key in LABELS else number(
                value, 1 if key == "level" else 0, 999 if key == "level" else 999999999)
    for group in ("skill", "gear"):
        for pair in getattr(args, group):
            if pair.count("=") != 1:
                raise ValueError("Expected a named skill or slot followed by = and its value.")
            name, value = pair.split("=")
            key = group + "." + clean(name, 48).replace("’", "'").casefold()
            if key in values:
                raise ValueError("Duplicate skill or gear slot.")
            values[key] = number(value, 1, 999) if group == "skill" else clean(value)
    if not values:
        raise ValueError("Supply at least one observed value.")
    return values


def run(args, path):
    profile = args.profile.lower()
    if not re.fullmatch(r"[a-z0-9_-]{1,24}", profile):
        raise ValueError("Use an alias of 1–24 letters, digits, underscores or hyphens.")
    writing = args.action == "record"
    if writing:
        update = fields(args)
        day = date.fromisoformat(args.date)
        if day > date.today():
            raise ValueError("Observation date is in the future.")
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    elif not path.is_file():
        raise ValueError("No saved snapshot. Record observed stats first.")
    db = sqlite3.connect(path.resolve().as_uri() + ("?mode=rwc" if writing else "?mode=ro"), uri=True)
    try:
        if writing:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY, profile TEXT, day TEXT, source TEXT,
                state TEXT, delta TEXT)""")
        last = db.execute("SELECT day, state, delta FROM notes WHERE profile=? ORDER BY id DESC LIMIT 1",
                          (profile,)).fetchone()
        if not last and not writing:
            raise ValueError("No observations saved for this alias.")
        state = json.loads(last[1]) if last else {}
        if writing:
            stamp = day.isoformat()
            if last and stamp < last[0]:
                raise ValueError("Older than the latest observation. Check the date and alias.")
            if update.get("level", 999) < state.get("level", [0])[0]:
                raise ValueError("Level decreased. Check the character or use another alias.")
            for key in ("server", "region", "faction", "job"):
                if key in state and key in update and state[key][0].casefold() != update[key].casefold():
                    raise ValueError(f"Different {key}. Check the character or use another alias.")
            delta = {}
            for key, value in update.items():
                old = state.get(key, [None])[0]
                if old != value:
                    delta[key] = [old, value]
                state[key] = [value, stamp, args.source]
            # A previously observed balance is unsafe after a level or rank change.
            if "points" not in update and "points" in state and any(
                    k == "level" or k.startswith("skill.") for k in delta):
                delta["points"] = [state.pop("points")[0], None]
            if not last or state != json.loads(last[1]):
                db.execute("INSERT INTO notes(profile,day,source,state,delta) VALUES (?,?,?,?,?)",
                           (profile, stamp, args.source, json.dumps(state), json.dumps(delta)))
            db.commit()
            return {"saved": profile, "date": stamp, "changes": delta}
        if args.action == "changes":
            return {"offline": profile, "date": last[0], "changes": json.loads(last[2])}
        result = {}
        for key, (value, stamp, source) in sorted(state.items()):
            section, _, label = key.partition(".")
            group = section if label else "stats"
            if args.group not in ("all", group):
                continue
            result.setdefault(stamp + " " + source, {}).setdefault(group, {})[label or key] = value
        return {"offline": profile, "observations": result}
    finally:
        db.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", default="main", help="Separate alias for each character")
    sub = p.add_subparsers(dest="action", required=True)
    show = sub.add_parser("show", help="Read saved values grouped by observation date and source")
    show.add_argument("--group", choices=("stats", "skill", "gear", "all"), default="all")
    sub.add_parser("changes", help="Read the last saved change set")
    record = sub.add_parser("record", help="Save explicitly observed fields only")
    record.add_argument("--source", choices=("player", "screenshot", "profile"), required=True)
    record.add_argument("--date", default=date.today().isoformat(), help="Observation day YYYY-MM-DD")
    for key in STATS:
        record.add_argument("--" + key)
    record.add_argument("--skill", action="append", default=[], metavar="NAME=RANK")
    record.add_argument("--gear", action="append", default=[], metavar="SLOT=ITEM")
    args = p.parse_args()
    try:
        print(json.dumps(run(args, store_path()), ensure_ascii=False, separators=(",", ":")))
    except (OSError, ValueError, sqlite3.Error) as error:
        print(f"Snapshot unavailable: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
