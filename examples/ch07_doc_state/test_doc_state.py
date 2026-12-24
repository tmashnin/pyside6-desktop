"""Тесты примера главы 7. Запуск: python -m unittest test_doc_state -v"""

import unittest

from doc_state import DocState


class DocStateTests(unittest.TestCase):
    def test_new_document_is_not_modified(self):
        self.assertFalse(DocState("привет").is_modified)

    def test_edit_marks_modified(self):
        d = DocState("привет")
        d.text += "!"
        self.assertTrue(d.is_modified)

    def test_edit_and_undo_back_to_saved_text_is_not_modified(self):
        d = DocState("а")
        d.text = "ab"
        d.text = "а"
        self.assertFalse(d.is_modified)

    def test_save_resets_state(self):
        d = DocState("а")
        d.text = "ab"
        d.mark_saved()
        self.assertTrue(d.can_close_without_asking())


if __name__ == "__main__":
    unittest.main()
