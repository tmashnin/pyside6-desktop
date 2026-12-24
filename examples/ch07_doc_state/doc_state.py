"""Пример главы 7 (раздел 7.4): состояние документа без окна — когда спрашивать о несохранённом."""


class DocState:
    def __init__(self, text: str = ""):
        self._saved_text = text
        self.text = text

    @property
    def is_modified(self) -> bool:
        return self.text != self._saved_text

    def mark_saved(self):
        self._saved_text = self.text

    def can_close_without_asking(self) -> bool:
        return not self.is_modified
