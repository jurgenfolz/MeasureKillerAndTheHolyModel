"""Gregor, the lord of the realm. He punishes the hero for deleting a used measure.

He appears in a mist of dust, walks slowly up to the frozen hero, burns him with a fireball and vanishes in the mist again.
The world runs only him, the hero and the effects while he is around, see World.update.
"""

import pygame

from measure_killer.animation import Animation, mirrored
from measure_killer.assets import Assets
from measure_killer.game.camera import Camera
from measure_killer.game.projectiles import FIRE_COLORS

WALK_SPRITE = "characters/gregor/gregor_reference_walking.png"
CAST_SPRITE = "characters/gregor/gregor_fireball_castingt.png"
FIREBALL_SPRITE = "effects/fireball.png"
FEET_MARGIN = 3  # his feet end this many pixel rows above the bottom of the frame
WALK_FPS = 8.0
CAST_FPS = 7.0
APPEAR_DISTANCE = 260.0  # how far from the hero he steps out of the mist
WALK_SPEED = 55.0
CAST_DISTANCE = 120.0  # he stops and casts from here
MIST_TIME = 0.6  # how long the mist hides him when he comes and when he goes
FIREBALL_SPEED = 420.0
HAND = (26, 44)  # where the fireball leaves, in pixels in front of his middle and below his head


class Gregor:
    def __init__(self, x: float, y: float, facing: int, assets: Assets):
        """Place Gregor with his feet on (x, y), facing left (-1) or right (1)."""
        self.feet = pygame.Vector2(x, y)
        self.facing = facing
        self.walk = _both_ways(assets.strip(WALK_SPRITE), WALK_FPS, loop=True)
        self.cast = _both_ways(assets.strip(CAST_SPRITE), CAST_FPS, loop=False)
        self.fireball_animation = Animation(assets.frames(FIREBALL_SPRITE, 16, 16, scale=2), fps=12)
        self.fireball: pygame.Vector2 | None = None
        self.state = "appear"  # then "walk", "cast", "fireball" and "vanish"
        self.time = 0.0
        self.done = False

    @property
    def height(self) -> int:
        return self.walk[0].frames[0].get_height()

    def update(self, world, dt: float) -> None:
        self.time += dt
        player = world.player
        if self.state in ("appear", "walk"):
            self.feet.y = player.body.rect.bottom  # he walks on the hero's ground, wherever the hero lands
        if self.state == "appear" and self.time >= MIST_TIME:
            self._enter("walk")
        elif self.state == "walk":
            delta = player.center.x - self.feet.x
            self.facing = 1 if delta >= 0 else -1
            if abs(delta) <= CAST_DISTANCE:
                self._enter("cast")
            else:
                self.feet.x += self.facing * WALK_SPEED * dt
        elif self.state == "cast" and self.time >= self.cast[0].duration:
            self.fireball = self._hand()
            world.audio.play("cast")
            self._enter("fireball")
        elif self.state == "fireball":
            self._fly(world, dt)
        elif self.state == "vanish" and self.time >= MIST_TIME:
            self.done = True

    def _fly(self, world, dt: float) -> None:
        target = world.player.center
        step = FIREBALL_SPEED * dt
        if self.fireball.distance_to(target) <= step:
            self.fireball = None
            world.effects.fire_burst(target.x, target.y)
            world.audio.play("explosion", 0.7)
            world.camera.shake(8)
            world.player.die(world)
            world.effects.mist(self.feet.x, self.feet.y, self.height)
            self._enter("vanish")
            return
        self.fireball.move_towards_ip(target, step)
        if world.effects.wants_trail():
            world.effects.ember(self.fireball.x, self.fireball.y, FIRE_COLORS)

    def _enter(self, state: str) -> None:
        self.state = state
        self.time = 0.0

    def _hand(self) -> pygame.Vector2:
        return pygame.Vector2(self.feet.x + self.facing * HAND[0], self.feet.y - self.height + HAND[1])

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        if self.fireball is not None:
            frame = self.fireball_animation.frame(self.time)
            surface.blit(frame, frame.get_rect(center=camera.to_screen(self.fireball.x, self.fireball.y)))
        if self._hidden():
            return
        right, left = self.walk if self.state == "walk" else self.cast
        animation = right if self.facing > 0 else left
        time = self.time if self.state in ("walk", "cast") else animation.duration  # he holds the last cast pose
        frame = animation.frame(time)
        width, height = frame.get_size()
        surface.blit(frame, camera.to_screen(self.feet.x - width / 2, self.feet.y - (height - FEET_MARGIN)))

    def _hidden(self) -> bool:
        """The mist hides him for the first part of his coming and the last part of his going."""
        if self.state == "appear":
            return self.time < MIST_TIME * 0.5
        return self.state == "vanish" and self.time > MIST_TIME * 0.4


def _both_ways(frames: list[pygame.Surface], fps: float, loop: bool) -> tuple[Animation, Animation]:
    return Animation(frames, fps, loop), Animation(mirrored(frames), fps, loop)
