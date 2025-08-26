import pygame
from Sprites.viewEntities.Button import Button
from config import Config
from assets import GREEN, BUTTON_GRAY, BACKGROUND_GRAY, WHITE, BLACK
from DataBaseDir.DataBase import db


class CustomScreen:
    def __init__(self, screen, scene_hub):
        self.screen = screen
        self.scene_hub = scene_hub
        self.background_color = BACKGROUND_GRAY

        # Кнопки
        self.back_button = Button(50, 50, 150, 50, "Назад", BUTTON_GRAY, GREEN)
        self.add_button = Button(Config.X_SCREEN - 100, 50, 50, 50, "+", BUTTON_GRAY, GREEN)

        # Список кнопок таблиц
        self.table_buttons = []

        # Активное текстовое поле
        self.active_text_input = False
        self.input_text = ""
        self.input_rect = pygame.Rect(0, 0, 200, 40)

        # Загружаем существующие таблицы
        self.load_tables()

    def load_tables(self):
        """Загружает таблицы из базы данных и создает кнопки для них"""
        self.table_buttons = []
        tables = db.get_all_tables()

        for i, table_name in enumerate(tables):
            y_position = 150 + i * 70
            table_button = Button(
                Config.X_SCREEN // 2 - 150,
                y_position,
                300, 50,
                table_name,
                BUTTON_GRAY,
                GREEN
            )
            self.table_buttons.append((table_button, table_name))

    def update(self):
        self.back_button.update()
        self.add_button.update()

        for button, _ in self.table_buttons:
            button.update()

    def draw(self):
        self.screen.fill(self.background_color)

        # Рисуем кнопки
        self.back_button.draw(self.screen)
        self.add_button.draw(self.screen)

        # Рисуем кнопки таблиц
        for button, _ in self.table_buttons:
            button.draw(self.screen)

        # Рисуем текстовое поле, если активно
        if self.active_text_input:
            pygame.draw.rect(self.screen, WHITE, self.input_rect)
            pygame.draw.rect(self.screen, BLACK, self.input_rect, 2)

            font = pygame.font.Font(None, 32)
            text_surface = font.render(self.input_text, True, BLACK)
            self.screen.blit(text_surface, (self.input_rect.x + 5, self.input_rect.y + 5))

    def event_handler(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.is_clicked():
                self.scene_hub.current_scene = "MainMenuScreen"
                return

            if self.add_button.is_clicked():
                self.active_text_input = True
                self.input_text = ""
                self.input_rect.center = (Config.X_SCREEN // 2, 100)
                return

            # Проверяем клики по кнопкам таблиц
            for button, table_name in self.table_buttons:
                if button.is_clicked():
                    # Переходим на экран управления данными таблицы
                    self.scene_hub.current_scene = "DataBaseManagerScreen"
                    # Передаем название таблицы в следующий экран
                    self.scene_hub.current_scene.set_table_name(table_name)
                    return

        if event.type == pygame.KEYDOWN and self.active_text_input:
            if event.key == pygame.K_RETURN:
                if self.input_text.strip():
                    self.create_new_table(self.input_text.strip())
                self.active_text_input = False
            elif event.key == pygame.K_ESCAPE:
                self.active_text_input = False
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
            elif event.unicode.isprintable():
                self.input_text += event.unicode

    def create_new_table(self, table_name):
        """Создает новую таблицу в базе данных"""
        db.create_table(table_name)
        # Перезагружаем список таблиц
        self.load_tables()