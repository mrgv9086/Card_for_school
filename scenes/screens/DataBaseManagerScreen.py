import pygame
from Sprites.viewEntities.Button import Button
from config import Config
from assets import GREEN, BUTTON_GRAY, BACKGROUND_GRAY, WHITE, BLACK, RED
from DataBaseDir.DataBase import db


class DataBaseManagerScreen:
    def __init__(self, screen, scene_hub):
        self.screen = screen
        self.scene_hub = scene_hub
        self.background_color = BACKGROUND_GRAY

        # Кнопки
        self.back_button = Button(50, 50, 150, 50, "Назад", BUTTON_GRAY, GREEN)
        self.add_button = Button(Config.X_SCREEN - 100, 50, 50, 50, "+", BUTTON_GRAY, GREEN)

        # Данные таблицы
        self.table_name = None
        self.definitions = []

        # Активное текстовое поле
        self.active_text_input = False
        self.input_text = ""
        self.input_rect = pygame.Rect(0, 0, 400, 40)
        self.current_field = None  # 'definition' или 'verification'
        self.editing_id = None  # ID редактируемой записи

    def set_table_name(self, table_name):
        """Устанавливает название таблицы и загружает данные"""
        self.table_name = table_name
        self.load_definitions()

    def load_definitions(self):
        """Загружает определения из таблицы"""
        if self.table_name:
            self.definitions = db.get_all_definitions(self.table_name)

    def update(self):
        self.back_button.update()
        self.add_button.update()

    def draw(self):
        self.screen.fill(self.background_color)

        # Рисуем кнопки
        self.back_button.draw(self.screen)
        self.add_button.draw(self.screen)

        # Отображаем название таблицы
        if self.table_name:
            font = pygame.font.Font(None, 48)
            title_text = font.render(f"Таблица: {self.table_name}", True, WHITE)
            self.screen.blit(title_text, (Config.X_SCREEN // 2 - title_text.get_width() // 2, 20))

        # Отображаем определения и проверки
        font = pygame.font.Font(None, 32)
        y_position = 120

        # Заголовки столбцов
        def_text = font.render("Определение", True, WHITE)
        ver_text = font.render("Проверка", True, WHITE)
        self.screen.blit(def_text, (100, y_position))
        self.screen.blit(ver_text, (Config.X_SCREEN // 2 + 50, y_position))

        y_position += 40

        for definition_id, definition, verification in self.definitions:
            # Определение
            def_surface = font.render(definition, True, WHITE)
            self.screen.blit(def_surface, (100, y_position))

            # Проверка
            ver_surface = font.render(verification, True, WHITE)
            self.screen.blit(ver_surface, (Config.X_SCREEN // 2 + 50, y_position))

            # Кнопка удаления
            del_button = Button(Config.X_SCREEN - 100, y_position, 80, 30, "Удалить", RED, BUTTON_GRAY)
            del_button.draw(self.screen)

            # Кнопка редактирования
            edit_button = Button(Config.X_SCREEN - 200, y_position, 80, 30, "Редакт.", GREEN, BUTTON_GRAY)
            edit_button.draw(self.screen)

            y_position += 40

        # Рисуем текстовое поле, если активно
        if self.active_text_input:
            pygame.draw.rect(self.screen, WHITE, self.input_rect)
            pygame.draw.rect(self.screen, BLACK, self.input_rect, 2)

            field_text = font.render(f"{self.current_field}: ", True, WHITE)
            self.screen.blit(field_text, (self.input_rect.x - 150, self.input_rect.y + 5))

            text_surface = font.render(self.input_text, True, BLACK)
            self.screen.blit(text_surface, (self.input_rect.x + 5, self.input_rect.y + 5))

    def event_handler(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.is_clicked():
                self.scene_hub.current_scene = "CustomScreen"
                return

            if self.add_button.is_clicked():
                self.start_new_entry()
                return

            # Проверяем клики по кнопкам удаления и редактирования
            y_position = 160
            for definition_id, definition, verification in self.definitions:
                # Проверяем кнопку удаления
                if pygame.Rect(Config.X_SCREEN - 100, y_position, 80, 30).collidepoint(pygame.mouse.get_pos()):
                    db.delete_definition(self.table_name, definition_id)
                    self.load_definitions()
                    return

                # Проверяем кнопку редактирования
                if pygame.Rect(Config.X_SCREEN - 200, y_position, 80, 30).collidepoint(pygame.mouse.get_pos()):
                    self.start_edit_entry(definition_id, definition, verification)
                    return

                y_position += 40

        if event.type == pygame.KEYDOWN and self.active_text_input:
            if event.key == pygame.K_RETURN:
                self.save_entry()
                self.active_text_input = False
            elif event.key == pygame.K_ESCAPE:
                self.active_text_input = False
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
            elif event.unicode.isprintable():
                self.input_text += event.unicode

    def start_new_entry(self):
        """Начинает создание новой записи"""
        self.active_text_input = True
        self.input_text = ""
        self.current_field = 'definition'
        self.editing_id = None
        self.input_rect.center = (Config.X_SCREEN // 2, 500)
        self.definition_text = ""
        self.verification_text = ""

    def start_edit_entry(self, definition_id, definition, verification):
        """Начинает редактирование существующей записи"""
        self.active_text_input = True
        self.input_text = definition
        self.current_field = 'definition'
        self.editing_id = definition_id
        self.input_rect.center = (Config.X_SCREEN // 2, 500)
        self.definition_text = definition
        self.verification_text = verification

    def save_entry(self):
        """Сохраняет текущую запись"""
        if self.current_field == 'definition':
            self.definition_text = self.input_text
            self.current_field = 'verification'
            self.input_text = self.verification_text if hasattr(self, 'verification_text') else ""
        else:
            self.verification_text = self.input_text

            if self.editing_id:
                # Обновляем существующую запись
                db.update_definition(self.table_name, self.editing_id, self.definition_text, self.verification_text)
            else:
                # Создаем новую запись
                db.insert_definition(self.table_name, self.definition_text, self.verification_text)

            self.load_definitions()
            self.active_text_input = False