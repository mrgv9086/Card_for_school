import os
class Config:

    # Настройка папки игры
    game_folder = os.path.dirname(__file__)
    current_volume = 20

    # Настройки окна
    X_SCREEN = 1080
    Y_SCREEN = 720
    CAPTION = "I love cats!!!"

    FPS = 60
