import unittest
from dfix_parser import classify_message, format_notification

class ParserTests(unittest.TestCase):
    def test_ru_order(self):
        self.assertEqual(classify_message("Нужен саунд-дизайн и сведение для рекламы")["category"], "order")
    def test_ru_partner(self):
        self.assertEqual(classify_message("Ищем видеомонтажера для сотрудничества")["category"], "partner")
    def test_en_order(self):
        self.assertEqual(classify_message("Looking for a sound designer for a short film")["category"], "order")
    def test_both(self):
        self.assertEqual(classify_message("Ищем видеопродакшн, нужен звукорежиссер")["category"], "both")
    def test_course(self):
        self.assertTrue(classify_message("Бесплатный курс по sound design, вебинар")["filtered"])
    def test_empty(self):
        self.assertEqual(classify_message("")["category"], "irrelevant")
    def test_newlines(self):
        r = classify_message("Нужен мастеринг")
        s = format_notification("Нужен мастеринг", r, author="Иван", link="https://t.me/a/1")
        self.assertIn("\n", s)
        self.assertNotIn("\\n", s)
        self.assertIn("https://t.me/a/1", s)

if __name__ == "__main__":
    unittest.main()
