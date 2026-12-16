#!/usr/bin/env python3
"""Generate Unimatrix Zero's skill trees for Pufferfish's Skills.

Writes the server datapack `server/datapacks/unimatrix-skills/` and the player
guide `docs/SKILL_TREES.md` from the designs in `trees.py`:

    python3 scripts/skills/build_skill_trees.py           # write the files
    python3 scripts/skills/build_skill_trees.py --check   # fail if they are stale
    python3 scripts/skills/build_skill_trees.py --report  # pacing and stat totals

Layout: a root in the centre and branches radiating outwards. A branch repeats
segments of 15 skills: two trunk skills, a fork into two parallel lanes of four,
a crossroads (two larger skills that exclude each other), and a side path of
two skills ending in a larger one. It ends in a capstone. A tree has more skills
than points, and only one capstone per tree can be taken.

Behaviour of Pufferfish's Skills 0.19.2 that the designs rely on (read from its
code): all matching experience rules are added together; every event's result is
rounded to a whole number, so small fractions give nothing; crafting and
smelting sources fire only for the crafting grid and furnace result slots.
Percentages use `multiply_base`, because most of Pufferfish's Attributes modify
a changing value (damage, fall distance in blocks, armour points) and a flat
addition would be in those units. Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PACK_DIR = REPO / "server" / "datapacks" / "unimatrix-skills"
GUIDE = REPO / "docs" / "SKILL_TREES.md"
NAMESPACE = "unimatrix"
PACK_FORMAT = 121  # Minecraft 26.3 data packs

STEP = 34          # pixels between rows along a branch
FIRST_RING = 56    # distance of a branch's first skill from the root
LANE = 34          # sideways offset of the two lanes
SPUR = 68          # sideways offset of the side path
CROSS = 21         # sideways offset of the two crossroads skills
MIN_GAP = 30       # closest two skills may be
FIRST_POINT_HOURS = 0.1  # focused play for the first point in a tree
CURVE = 1.5        # how steeply later points get slower
INT_MAX = 2**31 - 1


@dataclass(frozen=True)
class Bonus:
    attribute: str
    value: float
    operation: str
    stat: str        # name shown to players, e.g. "melee damage"
    percent: bool
    unit: str = ""

    @property
    def label(self) -> str:
        if self.percent:
            return f"{self.value * 100:+.4g}% {self.stat}"
        return f"{self.value:+.4g} {self.stat}"


@dataclass(frozen=True)
class Node:
    title: str
    icon: str
    bonuses: tuple[Bonus, ...]
    frame: str = "task"   # task, goal (larger skill) or challenge (capstone)
    cost: int = 1
    ability: str = ""     # what a capstone lets the player do, in words
    tag: str = ""         # player tag its functions look for; see capstones.py


@dataclass
class Branch:
    name: str
    summary: str
    trunk: Node
    lane_a: Node
    lane_b: Node
    side: Node                       # two per side path
    gem: Node                        # end of each side path
    choice: tuple[Node, Node]        # crossroads: take one
    capstone: Node


@dataclass
class Tree:
    id: str
    title: str
    icon: str
    background: str
    summary: str
    earning: list[str]
    sources: list[dict]
    points: int                      # level limit; one point per level
    hours: float                     # focused play to earn every point
    rate: float                      # experience per hour the pacing assumes
    root: Node
    branches: list[Branch]
    segments: int = 4
    lead: int = 0                    # extra trunk skills before the first fork


@dataclass
class Built:
    category: dict
    definitions: dict
    skills: dict
    connections: dict
    experience: dict
    nodes: dict[str, Node] = field(default_factory=dict)
    crossroads: list[tuple[str, str]] = field(default_factory=list)
    capstones: list[str] = field(default_factory=list)


# --- Pacing ---------------------------------------------------------------------


def curve(tree: Tree) -> tuple[int, float]:
    """(base, slope) of `base + slope * level ^ CURVE`, the experience each level costs."""
    base = FIRST_POINT_HOURS * tree.rate
    total = tree.hours * tree.rate
    weight = sum(level ** CURVE for level in range(tree.points))
    slope = (total - base * tree.points) / weight
    if slope <= 0:
        raise ValueError(f"{tree.id}: {tree.hours} hours is too short for {tree.points} points")
    return round(base), slope


def level_costs(tree: Tree) -> list[float]:
    base, slope = curve(tree)
    return [base + slope * level ** CURVE for level in range(tree.points)]


def hours_to(tree: Tree, points: int) -> float:
    return sum(level_costs(tree)[:points]) / tree.rate


# --- Building -------------------------------------------------------------------


def definition(n: Node, required_spent: int = 0) -> dict:
    out = {
        "title": n.title,
        "description": "\n".join(([n.ability] if n.ability else []) + [b.label for b in n.bonuses]),
        "icon": {"type": "item", "data": {"item": n.icon}},
        "frame": {"type": "advancement", "data": {"frame": n.frame}},
        "rewards": [{"type": "puffish_skills:attribute",
                     "data": {"attribute": b.attribute, "value": b.value, "operation": b.operation}}
                    for b in n.bonuses]
        + ([{"type": "puffish_skills:tag", "data": {"tag": f"unimatrix.{n.tag}"}}] if n.tag else []),
    }
    if n.cost != 1:
        out["cost"] = n.cost
    if n.frame != "task":
        out["size"] = 1.15 if n.frame == "goal" else 1.3
    if required_spent:
        out["required_spent_points"] = required_spent
    return out


def slug(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")


def build(tree: Tree) -> Built:
    b = Built({}, {}, {}, {}, {})
    normal: list[list[str]] = []
    exclusive: list[list[str]] = []

    def place(sid: str, key: str, n: Node, x: float, y: float, root: bool = False, spent: int = 0) -> str:
        d = definition(n, spent)
        if b.definitions.setdefault(key, d) != d:
            raise ValueError(f"{tree.id}: definition {key} defined twice differently")
        b.skills[sid] = {"definition": key, "x": round(x), "y": round(y), **({"root": True} if root else {})}
        b.nodes[sid] = n
        return sid

    place("root", "root", tree.root, 0, 0, root=True)
    count = len(tree.branches)
    for index, br in enumerate(tree.branches):
        angle = -math.pi / 2 + 2 * math.pi * index / count
        ux, uy = math.cos(angle), math.sin(angle)
        s = slug(br.name)
        row = 0

        def at(r: int, side: float) -> tuple[float, float]:
            d = FIRST_RING + STEP * r
            return ux * d - uy * side, uy * d + ux * side

        previous = ["root"]

        def link(sid: str) -> None:
            nonlocal previous
            normal.extend([p, sid] for p in previous)
            previous = [sid]

        for i in range(tree.lead):
            link(place(f"{s}_lead{i}", f"{s}_trunk", br.trunk, *at(row, 0)))
            row += 1
        for seg in range(tree.segments):
            for i in range(2):
                link(place(f"{s}_{seg}_trunk{i}", f"{s}_trunk", br.trunk, *at(row, 0)))
                row += 1
            fork, ends = previous[0], []
            for lane, n, sign in (("a", br.lane_a, 1), ("b", br.lane_b, -1)):
                last = fork
                for i in range(4):
                    sid = place(f"{s}_{seg}_{lane}{i}", f"{s}_lane_{lane}", n, *at(row + i, LANE * sign))
                    normal.append([last, sid])
                    last = sid
                ends.append(last)
            # The side path alternates sides and leaves the lane's second skill.
            lane, sign = ("a", 1) if seg % 2 == 0 else ("b", -1)
            last = f"{s}_{seg}_{lane}1"
            for i, (n, key) in enumerate(((br.side, "side"), (br.side, "side"), (br.gem, "gem"))):
                sid = place(f"{s}_{seg}_side{i}", f"{s}_{key}", n, *at(row + 1 + i, SPUR * sign))
                normal.append([last, sid])
                last = sid
            row += 4
            pair = []
            for i, n in enumerate(br.choice):
                sid = place(f"{s}_{seg}_choice{i}", f"{s}_choice{i}", n, *at(row, CROSS * (1 if i == 0 else -1)))
                normal.extend([e, sid] for e in ends)
                pair.append(sid)
            exclusive.append(pair)
            b.crossroads.append((pair[0], pair[1]))
            previous = pair
            row += 1
        cap = f"{s}_capstone"
        place(cap, cap, br.capstone, *at(row, 0), spent=round(tree.points * 0.4))
        link(cap)
        b.capstones.append(cap)
    exclusive += [[a, c] for i, a in enumerate(b.capstones) for c in b.capstones[i + 1:]]

    points = [(sid, v["x"], v["y"]) for sid, v in b.skills.items()]
    for i, (a, ax, ay) in enumerate(points):
        for c, cx, cy in points[i + 1:]:
            if math.hypot(ax - cx, ay - cy) < MIN_GAP:
                raise ValueError(f"{tree.id}: {a} and {c} overlap")
    if tree.points >= len(b.skills):
        raise ValueError(f"{tree.id}: {tree.points} points for {len(b.skills)} skills leaves no choices")

    base, slope = curve(tree)
    if sum(level_costs(tree)) > INT_MAX:
        raise ValueError(f"{tree.id}: experience total does not fit the mod's whole numbers")
    b.category = {"title": tree.title, "description": tree.summary,
                  "icon": {"type": "item", "data": {"item": tree.icon}},
                  "background": tree.background, "unlocked_by_default": True}
    b.experience = {"level_limit": tree.points,
                    "experience_per_level": {"type": "expression", "data": {
                        "expression": f"round({base} + {slope:.6g} * level ^ {CURVE})"}},
                    "sources": tree.sources}
    b.connections = {"normal": {"bidirectional": normal}, "exclusive": {"bidirectional": exclusive}}
    return b


# --- Balance --------------------------------------------------------------------


def most_possible(tree: Tree, built: Built) -> dict[tuple[str, str], float]:
    """Upper bound of each stat in one tree: the best-value skills its points can buy.

    Ignores that skills must be connected, so players always end up at or below it.
    """
    partner = {a: (c,) for a, c in built.crossroads} | {c: (a,) for a, c in built.crossroads}
    for cap in built.capstones:
        partner[cap] = tuple(c for c in built.capstones if c != cap)
    best: dict[tuple[str, str], float] = {}
    for key in {(x.attribute, x.operation) for n in built.nodes.values() for x in n.bonuses}:
        options = []
        for sid, n in built.nodes.items():
            gain = sum(abs(x.value) for x in n.bonuses if (x.attribute, x.operation) == key)
            if gain:
                options.append((gain / n.cost, gain, n.cost, sid))
        left, total, blocked = tree.points, 0.0, set()
        for _, gain, cost, sid in sorted(options, reverse=True):
            if sid in blocked or cost > left:
                continue
            left -= cost
            total += gain
            blocked.update(partner.get(sid, ()))
        best[key] = total
    return best


def totals(all_trees: list[Tree]) -> dict[tuple[str, str], tuple[float, Bonus, list[str]]]:
    out: dict = {}
    for t in all_trees:
        built = build(t)
        sample = {(x.attribute, x.operation): x for n in built.nodes.values() for x in n.bonuses}
        for key, value in most_possible(t, built).items():
            old = out.get(key, (0.0, sample[key], []))
            out[key] = (old[0] + value, old[1], old[2] + [t.title])
    return out


def check_design(all_trees: list[Tree], attributes: set[str], limits: dict[str, float]) -> None:
    for t in all_trees:
        for n in build(t).nodes.values():
            for x in n.bonuses:
                if x.attribute not in attributes:
                    raise ValueError(f"{t.id}/{n.title}: unknown attribute {x.attribute}")
    problems, seen = [], {}
    for (attribute, operation), (value, _, _) in totals(all_trees).items():
        if seen.setdefault(attribute, operation) != operation:
            problems.append(f"{attribute}: mixes {operation} and {seen[attribute]}")
        if attribute not in limits:
            problems.append(f"{attribute}: no limit set")
        elif value > limits[attribute] + 1e-9:
            problems.append(f"{attribute}: up to {value:.4g} over all trees, above the limit {limits[attribute]}")
    if problems:
        raise ValueError("design breaks its limits:\n  " + "\n  ".join(problems))


# --- Output ---------------------------------------------------------------------


def dump(data) -> str:
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def outputs() -> dict[Path, str]:
    import capstones
    import trees as design
    all_trees = design.trees()
    check_design(all_trees, design.ATTRIBUTES, design.LIMITS)
    files: dict[Path, str] = {}
    data = PACK_DIR / "data" / NAMESPACE
    files[PACK_DIR / "pack.mcmeta"] = dump({"pack": {
        "id": "unimatrix-skills", "min_format": PACK_FORMAT, "max_format": PACK_FORMAT,
        "description": "Unimatrix Zero skill trees (generated by scripts/skills/build_skill_trees.py)"}})
    files[data / "puffish_skills" / "config.json"] = dump({"version": 3, "categories": [t.id for t in all_trees]})
    for name, items in design.ITEM_TAGS.items():
        files[data / "tags" / "item" / f"{name}.json"] = dump(
            {"values": [{"id": i, "required": False} for i in items]})
    for path, content in capstones.files().items():
        files[PACK_DIR / "data" / path] = "\n".join(content) + "\n" if isinstance(content, list) else dump(content)
    built = []
    for t in all_trees:
        b = build(t)
        built.append((t, b))
        folder = data / "puffish_skills" / "categories" / t.id
        for name in ("category", "definitions", "skills", "connections", "experience"):
            files[folder / f"{name}.json"] = dump(getattr(b, name))
    files[GUIDE] = guide(built)
    return files


def guide(built: list[tuple[Tree, Built]]) -> str:
    def what(n: Node) -> str:
        return ", ".join(x.label for x in n.bonuses)

    def clock(h: float) -> str:
        return f"{h * 60:.0f} min" if h < 0.95 else f"{h:.0f} h"

    lines = [
        "# Unimatrix Zero — Skill trees", "",
        "Skill trees are a long-term project: you earn points in a tree by doing what it",
        "is about, and spend them only in that tree. The first points come quickly and",
        "later ones take longer. Every tree has more skills than points, so you choose a",
        "path and no two players need to end up the same.", "",
        "- **Small skills** cost 1 point and give a small bonus.",
        "- **Forks:** the path splits into two lanes with different bonuses. Take one, or",
        "  come back for the other later.",
        "- **Crossroads:** two larger skills (2 points). Taking one locks the other.",
        "- **Side paths** end in a larger skill (2 points).",
        "- **Capstones** (3 points) end each branch with a special ability and need 40%",
        "  of the tree's points spent first. You can have one per tree.", "",
        "The RPG Series class and weapon trees are separate.", "",
        "Times are estimates of focused play, not time online. This file is generated by",
        "`scripts/skills/build_skill_trees.py` from `scripts/skills/trees.py`; edit the",
        "design, not this page.", "",
        "| Tree | Skills | Points | First 10 points | Half the points | All points |",
        "|---|---|---|---|---|---|"]
    for t, b in built:
        lines.append(f"| [{t.title}](#{anchor(t.title)}) | {len(b.skills)} | {t.points} | "
                     f"{clock(hours_to(t, 10))} | {clock(hours_to(t, t.points // 2))} | {clock(t.hours)} |")
    for t, b in built:
        lines += ["", f"## {t.title}", "", t.summary, "", "**Earn points by:**", ""]
        lines += [f"- {e}" for e in t.earning]
        lines += ["", "| Branch | Small skills | Larger skills | Crossroads (one of) | Capstone |", "|---|---|---|---|---|"]
        for br in t.branches:
            small = "; ".join(dict.fromkeys(what(n) for n in (br.trunk, br.lane_a, br.lane_b, br.side)))
            lines.append(f"| **{br.name}:** {br.summary} | {small} | {br.gem.title}: {what(br.gem)} | "
                         f"{br.choice[0].title}: {what(br.choice[0])} *or* {br.choice[1].title}: {what(br.choice[1])} | "
                         f"**{br.capstone.title}:** {br.capstone.ability} {what(br.capstone)} |")
    lines += ["", "## The most you can get", "",
              "What a player could reach with every point in every tree, always choosing for",
              "that one bonus:", "", "| Bonus | At most | From |", "|---|---|---|"]
    for (_, _), (value, sample, names) in sorted(totals([t for t, _ in built]).items(), key=lambda kv: kv[1][1].stat):
        sign = -1 if sample.value < 0 else 1
        lines.append(f"| {sample.stat[0].upper() + sample.stat[1:]} | "
                     + (f"{sign * value * 100:+.0f}%" if sample.percent else f"{sign * value:+.3g}")
                     + f" | {', '.join(names)} |")
    return "\n".join(lines) + "\n"


def anchor(title: str) -> str:
    return "".join(c for c in title.lower().replace(" ", "-") if c.isalnum() or c == "-")


def report() -> None:
    import trees as design
    all_trees = design.trees()
    print(f"{'tree':12} {'skills':>6} {'points':>6} {'10 pts':>7} {'half':>6} {'all':>5}  last point")
    for t in all_trees:
        b = build(t)
        print(f"{t.id:12} {len(b.skills):6} {t.points:6} {hours_to(t, 10):6.1f}h {hours_to(t, t.points // 2):5.0f}h "
              f"{t.hours:4.0f}h  {level_costs(t)[-1] / t.rate:.1f}h")
    print(f"{'total':12} {sum(len(build(t).skills) for t in all_trees):6} {sum(t.points for t in all_trees):6} "
          f"{'':15} {sum(t.hours for t in all_trees):4.0f}h")
    for (attribute, _), (value, sample, names) in sorted(totals(all_trees).items()):
        shown = f"{value * 100:.0f}%" if sample.percent else f"{value:.3g}"
        limit = design.LIMITS[attribute]
        print(f"  {sample.stat:32} {shown:>6} of {f'{limit * 100:.0f}%' if sample.percent else f'{limit:g}':>5}  {', '.join(names)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if generated files differ from the designs")
    parser.add_argument("--report", action="store_true", help="print pacing and stat totals")
    args = parser.parse_args()
    if args.report:
        report()
        return 0
    files = outputs()
    extra = [p for p in PACK_DIR.rglob("*") if p.is_file() and p not in files] if PACK_DIR.exists() else []
    stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if args.check:
        for p in stale + extra:
            print(f"stale: {p.relative_to(REPO)}")
        return 1 if stale or extra else 0
    for p in extra:
        p.unlink()
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
