"""Reads level files.

A level is a JSON file in resources/levels.
Its "map" names a text file in resources/levels/maps, like "maps/level1.txt".
That file holds one map row per line, and every two characters are one tile.
A tile code is a letter and a digit, like "D1": the letter says what it is and the digit which variant.
Two spaces (or two dots) are air.
Materials have their codes in materials.py, and everything else is in SPAWN_LEGEND below.
The level file also holds the level's name, its look, its music and its dialogs.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from measure_killer.constants import LEVELS_DIR
from measure_killer.game.dialog import DialogLine
from measure_killer.game.materials import MATERIALS, Material

LEVEL_FILES = ("level1.json",)
CODE_WIDTH = 2  # characters per tile in a map row

# Codes that place something in the level. Materials have their own codes, see materials.py.
SPAWN_LEGEND = {
    "P1": "player",
    "N1": "pedro",
    "M1": "measure",
    "U1": "used_measure",
    "h1": "health",
    "k1": "checkpoint",
    "E1": "exit",
    "H1": "holy_model",
}
EMPTY = ("  ", "..")


@dataclass(frozen=True)
class Spawn:
    id: int
    kind: str
    x: int
    y: int


@dataclass(frozen=True)
class Trigger:
    """When the hero walks past column x, a conversation starts or the hero says something."""

    name: str
    x: int
    dialog: str | None = None
    say: str | None = None


@dataclass
class LevelData:
    name: str
    theme: str
    music: str
    rows: list[str]
    spawns: list[Spawn]
    dialogs: dict[str, list[DialogLine]] = field(default_factory=dict)
    start_dialog: str | None = None
    triggers: list[Trigger] = field(default_factory=list)

    def build_cells(self) -> list[list[Material | None]]:
        """Return a fresh terrain grid. Each call gives a new copy, so a restarted level is whole again."""
        return [[MATERIALS.get(code) for code in split_row(row)] for row in self.rows]


def split_row(row: str) -> list[str]:
    """Cut a map row into tile codes of two characters each."""
    return [row[i : i + CODE_WIDTH] for i in range(0, len(row), CODE_WIDTH)]


def pad_rows(rows: list[str]) -> list[str]:
    """Make every row as long as the widest one, rounded up so its last tile is whole."""
    width = max(len(row) for row in rows)
    width += width % CODE_WIDTH
    return [row.ljust(width) for row in rows]


def level_count() -> int:
    return len(LEVEL_FILES)


def load_level(index: int) -> LevelData:
    return load_level_file(LEVELS_DIR / LEVEL_FILES[index])


def load_level_file(path: Path) -> LevelData:
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    return parse_level(data, read_map(map_path(path, data)), path.name)


def map_path(level_path: Path, data: dict) -> Path:
    """Return the map file a level file points to. The name in the file is relative to the levels folder."""
    return level_path.parent / data["map"]


def read_map(path: Path) -> list[str]:
    """Read the rows of a map file. A last empty line, left by an editor, does not count as a row."""
    rows = path.read_text(encoding="utf-8").split("\n")
    if rows and rows[-1] == "":
        rows.pop()
    return rows


def parse_level(data: dict, rows: list[str], name: str) -> LevelData:
    """Turn the contents of a level file and its map rows into a level. The name is only used in error messages."""
    rows = pad_rows(rows)
    spawns = []
    for y, row in enumerate(rows):
        for x, code in enumerate(split_row(row)):
            if code in SPAWN_LEGEND:
                spawns.append(Spawn(len(spawns), SPAWN_LEGEND[code], x, y))
            elif code not in MATERIALS and code not in EMPTY:
                raise ValueError(f"{name}: unknown tile code {code!r} at column {x}, row {y}")
    if sum(s.kind == "player" for s in spawns) != 1:
        raise ValueError(f"{name}: the map needs exactly one 'P1' for the hero")
    dialogs = {
        name: [DialogLine(line["speaker"], line["text"]) for line in lines]
        for name, lines in data.get("dialogs", {}).items()
    }
    triggers = [
        Trigger(t.get("name", f"trigger{i}"), int(t["x"]), t.get("dialog"), t.get("say"))
        for i, t in enumerate(data.get("triggers", []))
    ]
    return LevelData(
        name=data["name"],
        theme=data.get("theme", "sky"),
        music=data.get("music", "level"),
        rows=rows,
        spawns=spawns,
        dialogs=dialogs,
        start_dialog=data.get("start_dialog"),
        triggers=triggers,
    )
