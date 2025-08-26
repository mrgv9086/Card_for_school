from scenes.screens.MainMenuScreen import MainMenuScreen
from scenes.screens.custom_card_scr import CustomScreen
from scenes.screens.DataBaseManagerScreen import DataBaseManagerScreen

__screens__ = {
    "MainMenuScreen": MainMenuScreen,
    "CustomScreen": CustomScreen,
    "DataBaseManagerScreen": DataBaseManagerScreen
}


class SceneHub:

    scene = None

    def __init__(self, screen):
        self.screen = screen

    @property
    def current_scene(self):
        return self.scene

    @current_scene.setter
    def current_scene(self, value):
        self.scene = __screens__[value](self.screen, self)
