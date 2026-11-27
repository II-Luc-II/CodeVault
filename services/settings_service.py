from PySide6.QtCore import QSettings


class SettingsService:

    DEFAULTS = {
        "general/remember_geometry": True,
        "appearance/theme": "dark",
        "editor/font_size": 13,
        "editor/syntax_theme": "auto",
        "backup/automatic": True,
        "backup/max_backups": 10,
        "backup/directory": "",
    }

    def __init__(self):

        self.settings = QSettings(
            "CodeVault",
            "CodeVault"
        )

    def get(self, key):

        default = self.DEFAULTS.get(key)

        if default is None:
            return self.settings.value(key)

        return self.settings.value(
            key,
            default,
            type=type(default)
        )

    def set(self, key, value):

        self.settings.setValue(key, value)
        self.settings.sync()

    def reset(self):

        for key in self.DEFAULTS:
            self.settings.remove(key)

        self.settings.sync()


settings = SettingsService()