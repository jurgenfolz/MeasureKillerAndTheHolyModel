"""The game over screen: the hero spent his last life."""

import pygame

from measure_killer.constants import DANGER_RED, SCREEN_H, SCREEN_W, SOFT_WHITE
from measure_killer.scene import Scene
from measure_killer.ui.menu import Menu, MenuItem
from measure_killer.ui.panel import dim, panel
from measure_killer.ui.text import draw_text


class GameOverScene(Scene):
    draws_below = True

    def __init__(self, app, level_index: int):
        super().__init__(app)
        self.level_index = level_index
        self.font = app.assets.font(16)
        self.big = app.assets.font(32)
        self.small = app.assets.font(8)
        self.menu = Menu(
            [MenuItem("TRY AGAIN", self._try_again), MenuItem("QUIT TO TITLE", self._quit_to_title)],
            self.font,
            app.audio,
            center=(SCREEN_W // 2, 330),
            spacing=40,
        )

    def _try_again(self) -> None:
        """Start the level over, with all lives back."""
        from measure_killer.scenes.gameplay import GameplayScene

        self.app.scenes.replace_all(GameplayScene(self.app, self.level_index))

    def _quit_to_title(self) -> None:
        from measure_killer.scenes.title import TitleScene

        self.app.scenes.replace_all(TitleScene(self.app))

    def handle_event(self, event: pygame.event.Event) -> None:
        self.menu.handle_event(event, self.app.mouse_pos())

    def draw(self, surface: pygame.Surface) -> None:
        dim(surface, 170)
        panel(surface, pygame.Rect(SCREEN_W // 2 - 200, 150, 400, 250))
        draw_text(surface, self.big, "GAME OVER", (SCREEN_W // 2, 200), DANGER_RED, "center")
        draw_text(surface, self.small, "THE UNUSED MEASURES WIN THIS ONE", (SCREEN_W // 2, 240), SOFT_WHITE, "center")
        self.menu.draw(surface)
        draw_text(surface, self.small, "TRY AGAIN STARTS THE LEVEL OVER WITH THREE LIVES", (SCREEN_W // 2, SCREEN_H - 40), SOFT_WHITE, "center")
