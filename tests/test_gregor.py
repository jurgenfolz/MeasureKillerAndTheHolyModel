"""Used measures, and Gregor's punishment for killing one."""

import pygame

from measure_killer.constants import DT
from measure_killer.game.enemies import UsedMeasure
from measure_killer.game.level import load_level
from measure_killer.game.player import PlayerInput
from measure_killer.game.world import START_LIVES
from tests.test_player import make_world

ROWS = ["                ", "P1    U1        ", "D1D1D1D1D1D1D1D1"]


def test_a_used_measure_only_walks_and_never_notices_the_hero(assets, audio):
    world = make_world(ROWS, assets, audio)
    used = world.enemies[0]
    assert isinstance(used, UsedMeasure)
    start = used.body.rect.centerx
    for _ in range(60):
        world.update(DT, PlayerInput(aim=world.player.center + (300, 0)))
    assert used.body.rect.centerx != start
    assert not used.alerted and world.player.health == 100


def test_killing_a_used_measure_brings_gregor_who_burns_the_hero(assets, audio):
    world = make_world(ROWS, assets, audio)
    player = world.player
    world.enemies[0].take_hit(world, 999, pygame.Vector2(1, 0), source="sword")
    assert world.gregor is not None and world.deleted == 0
    x_before = player.body.rect.centerx
    for _ in range(30):
        world.update(DT, PlayerInput(move=1, aim=player.center + (300, 0)))
    assert abs(player.body.rect.centerx - x_before) < 2  # frozen, the input is ignored
    for _ in range(60 * 12):
        world.update(DT, PlayerInput(move=1, aim=player.center + (300, 0)))
        if world.gregor is None:
            break
    assert world.gregor is None
    assert world.lives == START_LIVES - 1


def test_level_1_is_long_and_has_both_kinds_of_measures():
    level = load_level(0)
    kinds = [spawn.kind for spawn in level.spawns]
    assert len(level.rows[0]) // 2 >= 500
    assert kinds.count("used_measure") >= 8
    assert kinds.count("measure") >= 24
    assert kinds.count("exit") == 1
