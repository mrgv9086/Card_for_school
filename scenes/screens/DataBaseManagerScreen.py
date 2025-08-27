import pygame
from Sprites.viewEntities.Button import Button
from config import Config
from assets import GREEN, BUTTON_GRAY, BACKGROUND_GRAY, WHITE, BLACK, RED, BLUE, YELLOW
from DataBaseDir.DataBase import db


class DataBaseManagerScreen:
    def __init__(self, screen, scene_hub):
        self.screen = screen
        self.scene_hub = scene_hub
        self.background_color = BACKGROUND_GRAY

        # Кнопки
        self.back_button = Button(50, 50, 150, 50, "Назад", BUTTON_GRAY, GREEN)
        self.add_button = Button(Config.X_SCREEN - 250, 50, 50, 50, "+", BUTTON_GRAY, GREEN)
        self.save_button = Button(Config.X_SCREEN - 350, 50, 80, 50, "Сохранить", GREEN, BUTTON_GRAY)
        self.delete_table_button = Button(Config.X_SCREEN - 150, 50, 100, 50, "Удалить таблицу", RED, BUTTON_GRAY)

        # Данные таблицы
        self.table_name = None
        self.definitions = []

        # Новые данные для добавления
        self.new_data = []  # Список пар [определение, проверка]
        self.current_pair = ["", ""]  # Текущая пара [определение, проверка]
        self.current_field_index = 0  # 0 - определение, 1 - проверка

        # Активное текстовое поле
        self.active_text_input = False
        self.input_text = ""
        self.input_rect = pygame.Rect(0, 0, 400, 40)

        # Подтверждение удаления
        self.confirm_delete = False
        self.confirm_rect = pygame.Rect(Config.X_SCREEN // 2 - 200, Config.Y_SCREEN // 2 - 100, 400, 200)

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
        self.save_button.update()
        self.delete_table_button.update()

    def draw(self):
        self.screen.fill(self.background_color)

        # Рисуем кнопки
        self.back_button.draw(self.screen)
        self.add_button.draw(self.screen)
        self.save_button.draw(self.screen)
        self.delete_table_button.draw(self.screen)

        # Отображаем название таблицы
        if self.table_name:
            font = pygame.font.Font(None, 48)
            title_text = font.render(f"Таблица: {self.table_name}", True, WHITE)
            self.screen.blit(title_text, (Config.X_SCREEN // 2 - title_text.get_width() // 2, 20))

        # Отображаем существующие определения и проверки
        font = pygame.font.Font(None, 32)
        y_position = 120

        # Заголовки столбцов
        def_text = font.render("Определение", True, WHITE)
        ver_text = font.render("Проверка", True, WHITE)
        self.screen.blit(def_text, (100, y_position))
        self.screen.blit(ver_text, (Config.X_SCREEN // 2 + 50, y_position))

        y_position += 40

        # Отображаем существующие данные
        for definition_id, definition, verification in self.definitions:
            # Определение
            def_surface = font.render(definition[:50] + "..." if len(definition) > 50 else definition, True, WHITE)
            self.screen.blit(def_surface, (100, y_position))

            # Проверка
            ver_surface = font.render(verification[:50] + "..." if len(verification) > 50 else verification, True,
                                      WHITE)
            self.screen.blit(ver_surface, (Config.X_SCREEN // 2 + 50, y_position))

            # Кнопка удаления записи
            del_button_rect = pygame.Rect(Config.X_SCREEN - 100, y_position, 80, 30)
            pygame.draw.rect(self.screen, RED, del_button_rect)
            del_text = font.render("Удалить", True, WHITE)
            self.screen.blit(del_text, (Config.X_SCREEN - 95, y_position + 5))

            # Кнопка редактирования записи
            edit_button_rect = pygame.Rect(Config.X_SCREEN - 200, y_position, 80, 30)
            pygame.draw.rect(self.screen, BLUE, edit_button_rect)
            edit_text = font.render("Редакт.", True, WHITE)
            self.screen.blit(edit_text, (Config.X_SCREEN - 195, y_position + 5))

            y_position += 40

        # Отображаем новые данные, которые еще не сохранены
        new_data_y = y_position + 20
        if self.new_data or self.current_pair != ["", ""]:
            new_title = font.render("Новые данные (еще не сохранены):", True, GREEN)
            self.screen.blit(new_title, (100, new_data_y))
            new_data_y += 40

            for i, (definition, verification) in enumerate(self.new_data):
                def_surface = font.render(definition[:50] + "..." if len(definition) > 50 else definition, True, GREEN)
                ver_surface = font.render(verification[:50] + "..." if len(verification) > 50 else verification, True,
                                          GREEN)
                self.screen.blit(def_surface, (100, new_data_y))
                self.screen.blit(ver_surface, (Config.X_SCREEN // 2 + 50, new_data_y))
                new_data_y += 30

            # Текущая редактируемая пара
            if self.current_pair != ["", ""]:
                current_def = self.current_pair[0] if self.current_pair[0] else "[введите определение]"
                current_ver = self.current_pair[1] if self.current_pair[1] else "[введите проверку]"

                def_surface = font.render(current_def, True, YELLOW)
                ver_surface = font.render(current_ver, True, YELLOW)
                self.screen.blit(def_surface, (100, new_data_y))
                self.screen.blit(ver_surface, (Config.X_SCREEN // 2 + 50, new_data_y))

        # Рисуем текстовое поле, если активно
        if self.active_text_input:
            pygame.draw.rect(self.screen, WHITE, self.input_rect)
            pygame.draw.rect(self.screen, BLACK, self.input_rect, 2)

            field_name = "Определение" if self.current_field_index == 0 else "Проверка"
            field_text = font.render(f"{field_name}: ", True, WHITE)
            self.screen.blit(field_text, (self.input_rect.x - 150, self.input_rect.y + 5))

            text_surface = font.render(self.input_text, True, BLACK)
            self.screen.blit(text_surface, (self.input_rect.x + 5, self.input_rect.y + 5))

            # Подсказка
            hint_text = font.render("Enter - сохранить поле, Esc - отмена", True, WHITE)
            self.screen.blit(hint_text, (self.input_rect.x, self.input_rect.y + 50))

        # Окно подтверждения удаления
        if self.confirm_delete:
            pygame.draw.rect(self.screen, WHITE, self.confirm_rect)
            pygame.draw.rect(self.screen, BLACK, self.confirm_rect, 3)

            confirm_font = pygame.font.Font(None, 36)
            confirm_text = confirm_font.render("Удалить таблицу?", True, BLACK)
            self.screen.blit(confirm_text, (self.confirm_rect.centerx - confirm_text.get_width() // 2,
                                            self.confirm_rect.y + 30))

            table_text = confirm_font.render(f"'{self.table_name}'", True, RED)
            self.screen.blit(table_text, (self.confirm_rect.centerx - table_text.get_width() // 2,
                                          self.confirm_rect.y + 70))

            # Кнопка подтверждения
            yes_rect = pygame.Rect(self.confirm_rect.x + 50, self.confirm_rect.y + 120, 100, 40)
            pygame.draw.rect(self.screen, RED, yes_rect)
            yes_text = confirm_font.render("Да", True, WHITE)
            self.screen.blit(yes_text, (yes_rect.centerx - yes_text.get_width() // 2,
                                        yes_rect.centery - yes_text.get_height() // 2))

            # Кнопка отмены
            no_rect = pygame.Rect(self.confirm_rect.x + 250, self.confirm_rect.y + 120, 100, 40)
            pygame.draw.rect(self.screen, GREEN, no_rect)
            no_text = confirm_font.render("Нет", True, WHITE)
            self.screen.blit(no_text, (no_rect.centerx - no_text.get_width() // 2,
                                       no_rect.centery - no_text.get_height() // 2))

    def event_handler(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.confirm_delete:
                # Обработка кликов в окне подтверждения
                mouse_pos = pygame.mouse.get_pos()
                yes_rect = pygame.Rect(self.confirm_rect.x + 50, self.confirm_rect.y + 120, 100, 40)
                no_rect = pygame.Rect(self.confirm_rect.x + 250, self.confirm_rect.y + 120, 100, 40)

                if yes_rect.collidepoint(mouse_pos):
                    # Удаляем таблицу и возвращаемся назад
                    db.delete_table(self.table_name)
                    self.scene_hub.current_scene = "CustomScreen"
                    return
                elif no_rect.collidepoint(mouse_pos):
                    self.confirm_delete = False
                    return

            if self.back_button.is_clicked():
                self.scene_hub.current_scene = "CustomScreen"
                return

            if self.add_button.is_clicked():
                self.start_new_entry()
                return

            if self.save_button.is_clicked():
                self.save_all_data()
                return

            if self.delete_table_button.is_clicked():
                self.confirm_delete = True
                return

            # Проверяем клики по кнопкам удаления и редактирования записей
            y_position = 160
            for definition_id, definition, verification in self.definitions:
                # Проверяем кнопку удаления записи
                del_rect = pygame.Rect(Config.X_SCREEN - 100, y_position, 80, 30)
                if del_rect.collidepoint(pygame.mouse.get_pos()):
                    db.delete_definition(self.table_name, definition_id)
                    self.load_definitions()
                    return

                # Проверяем кнопку редактирования записи
                edit_rect = pygame.Rect(Config.X_SCREEN - 200, y_position, 80, 30)
                if edit_rect.collidepoint(pygame.mouse.get_pos()):
                    self.start_edit_entry(definition_id, definition, verification)
                    return

                y_position += 40

        if event.type == pygame.KEYDOWN and self.active_text_input:
            if event.key == pygame.K_RETURN:
                self.save_current_field()
            elif event.key == pygame.K_ESCAPE:
                self.active_text_input = False
                self.input_text = ""
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
            elif event.unicode.isprintable():
                self.input_text += event.unicode

    def start_new_entry(self):
        """Начинает ввод новой пары определение-проверка"""
        self.active_text_input = True
        self.input_text = ""
        self.current_field_index = 0
        self.input_rect.center = (Config.X_SCREEN // 2, Config.Y_SCREEN - 150)
        self.current_pair = ["", ""]

    def save_current_field(self):
        """Сохраняет текущее поле и переходит к следующему"""
        if self.current_field_index == 0:
            # Сохраняем определение
            self.current_pair[0] = self.input_text
            self.current_field_index = 1
            self.input_text = self.current_pair[1]
        else:
            # Сохраняем проверку и добавляем пару в список
            self.current_pair[1] = self.input_text
            self.new_data.append(self.current_pair.copy())
            self.current_pair = ["", ""]
            self.current_field_index = 0
            self.input_text = ""

        # Если вернулись к определению, продолжаем ввод
        if self.current_field_index == 0 and not self.input_text:
            self.active_text_input = False

    def save_all_data(self):
        """Сохраняет все новые данные в базу данных"""
        for definition, verification in self.new_data:
            if definition and verification:  # Проверяем, что оба поля заполнены
                db.insert_definition(self.table_name, definition, verification)

        self.new_data = []
        self.current_pair = ["", ""]
        self.load_definitions()  # Перезагружаем данные из базы

    def start_edit_entry(self, definition_id, definition, verification):
        """Начинает редактирование существующей записи"""
        self.active_text_input = True
        self.input_text = definition
        self.current_field_index = 0
        self.editing_id = definition_id
        self.input_rect.center = (Config.X_SCREEN // 2, Config.Y_SCREEN - 150)
        self.definition_text = definition
        self.verification_text = verification

    def save_edited_entry(self):
        """Сохраняет отредактированную запись"""
        if self.current_field_index == 0:
            self.definition_text = self.input_text
            self.current_field_index = 1
            self.input_text = self.verification_text
        else:
            self.verification_text = self.input_text
            db.update_definition(self.table_name, self.editing_id, self.definition_text, self.verification_text)
            self.load_definitions()
            self.active_text_input = False