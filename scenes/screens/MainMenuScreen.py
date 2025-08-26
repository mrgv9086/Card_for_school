import pygame

from Sprites.viewEntities.Button import Button
from config import Config
from assets import GREEN, BUTTON_GRAY, FON_MAIN_MENU


class MainMenuScreen:

    def __init__(self, screen, scene_hub):
        # Создание кнопок
        self.exit_button = Button(Config.X_SCREEN // 2 - 150, Config.Y_SCREEN // 2 + 250, 300, 50, "Выход", BUTTON_GRAY, GREEN)
        self.custom_screen_button = Button(Config.X_SCREEN // 2 - 150, Config.Y_SCREEN // 2 + 180, 300, 50,"экран добавления", BUTTON_GRAY, GREEN)
        self.screen = screen
        self.scene_hub = scene_hub
        self.main_fon = FON_MAIN_MENU #фон

    def update(self):
        self.exit_button.update()
        self.custom_screen_button.update()

    def draw(self):
        self.screen.fill(self.main_fon)
        self.exit_button.draw(self.screen)
        self.custom_screen_button.draw(self.screen)

    def event_handler(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.custom_screen_button.is_clicked():
                self.scene_hub.current_scene = "CustomScreen"
            elif self.exit_button.is_clicked():
                pygame.quit()
