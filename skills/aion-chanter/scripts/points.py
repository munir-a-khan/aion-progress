"""Check a proposed AION 2 base-rank budget. No game interaction."""
import argparse

# Indexed by destination rank. Rank 1 is learned for free.
COSTS = (0, 0, 1, 1, 1, 2, 2, 2, 4, 4, 4)


def plan(budget, choices):
    if budget < 0:
        raise ValueError("Use a nonnegative skill point budget.")
    seen = set()
    lines = []
    for entry in choices:
        skill, start, target = entry.split(":")
        name = " ".join(skill.replace("_", " ").split())
        if not name or name.casefold() in seen:
            raise ValueError("Include each named skill only once.")
        seen.add(name.casefold())
        start, target = int(start), int(target)
        if not 1 <= start <= target <= 10:
            raise ValueError("Use increasing base ranks from 1 to 10.")
        cost = sum(COSTS[start + 1:target + 1])
        budget -= cost
        if budget < 0:
            raise ValueError(f"Short by {-budget} at {name}. Lower a target.")
        unit = "point" if cost == 1 else "points"
        lines.append(f"{name} {start} -> {target} | {cost} {unit} | {budget} left")
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("budget", type=int)
    parser.add_argument("choices", nargs="+", metavar="Skill:base:target")
    args = parser.parse_args()
    try:
        print(*plan(args.budget, args.choices), sep="\n")
    except ValueError as error:
        parser.error(str(error))
