"""Lives: three deaths and the game is over."""

from measure_killer.constants import DT
from measure_killer.game.player import PlayerInput
from measure_killer.game.world import RESPAWN_DELAY, START_LIVES
from tests.test_player import make_world


def test_the_hero_comes_back_until_his_last_life(assets, audio):
    world = make_world(["        ", "    P1  ", "D1D1D1D1"], assets, audio)
    for death in range(1, START_LIVES + 1):
        world.player.die(world)
        for _ in range(int(RESPAWN_DELAY / DT) + 2):
            world.update(DT, PlayerInput())
        assert world.lives == START_LIVES - death
        if death < START_LIVES:
            assert world.player.alive and world.outcome is None
    assert not world.player.alive
    assert world.outcome == "game_over"


def test_lives_survive_a_save(assets, audio):
    world = make_world(["        ", "    P1  ", "D1D1D1D1"], assets, audio)
    world.lives = 1
    data = world.snapshot()
    fresh = make_world(["        ", "    P1  ", "D1D1D1D1"], assets, audio)
    fresh.restore(data)
    assert fresh.lives == 1
