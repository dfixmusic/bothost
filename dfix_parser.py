
# -*- coding: utf-8 -*-
import unittest

from dfix_parser import VERSION, classify_message, format_notification


class ParserTests(unittest.TestCase):

    def category(self, message):
        return classify_message(message)["category"]

    def test_version(self):
        self.assertEqual(VERSION, "0.2.0")

    # Прямые аудиозаказы
    def test_ru_order_sound_design(self):
        self.assertEqual(
            self.category("Нужен саунд-дизайн и сведение для рекламы"),
            "order",
        )

    def test_ru_order_sound_engineer(self):
        self.assertEqual(
            self.category("Ищем звукорежиссера на проект"),
            "order",
        )

    def test_ru_order_dialogue_cleanup(self):
        self.assertEqual(
            self.category("Ищем специалиста для чистки диалогов фильма"),
            "order",
        )

    def test_yanochka_sync_recovery(self):
        message = (
            "Ищем звукорежиссёра постпродакшна для восстановления "
            "синхронизации и дорожек"
        )
        result = classify_message(message)

        self.assertEqual(result["category"], "order")
        self.assertIn("audio_sync_conform", result["services"])
        self.assertEqual(result["priority"], "high")

    def test_en_order(self):
        self.assertEqual(
            self.category("Looking for a sound designer for a short film"),
            "order",
        )

    def test_en_audio_post(self):
        self.assertEqual(
            self.category("We need an audio post production specialist"),
            "order",
        )

    # Самореклама и поиск работы
    def test_sound_engineer_self_promotion(self):
        self.assertEqual(
            self.category(
                "Предлагаю услуги звукорежиссера и саунд-дизайнера"
            ),
            "irrelevant",
        )

    def test_mixer_seeking_work(self):
        self.assertEqual(
            self.category(
                "Я звукорежиссер, ищу проекты и постоянную работу"
            ),
            "irrelevant",
        )

    def test_editor_self_promotion_with_sound(self):
        self.assertEqual(
            self.category(
                "Видеомонтажер, предлагаю монтаж и чистку звука"
            ),
            "irrelevant",
        )

    def test_information_about_mastering(self):
        self.assertEqual(
            self.category(
                "Сравнение ручного и AI-мастеринга: мой обзор"
            ),
            "irrelevant",
        )

    def test_audio_term_alone_is_not_order(self):
        self.assertEqual(
            self.category("В этом проекте был сложный саунд-дизайн"),
            "irrelevant",
        )

    def test_course(self):
        result = classify_message(
            "Бесплатный курс по sound design, вебинар"
        )
        self.assertTrue(result["filtered"])
        self.assertEqual(result["category"], "irrelevant")

    # Поиск специалистов других профессий
    def test_video_editor_is_not_partner(self):
        self.assertEqual(
            self.category("Ищем видеомонтажера для сотрудничества"),
            "irrelevant",
        )

    def test_smm_is_not_audio_order(self):
        self.assertEqual(
            self.category("Ищем SMM-специалиста"),
            "irrelevant",
        )

    def test_casting_is_not_audio_post_order(self):
        self.assertEqual(
            self.category("Для короткого метра ищем актеров дубляжа"),
            "irrelevant",
        )

    # Смежные задачи
    def test_adjacent_animation_voiceover(self):
        self.assertEqual(
            self.category(
                "Ищем AI-аниматора для 10 роликов с AI voiceover"
            ),
            "adjacent_opportunity",
        )

    def test_adjacent_animation_music(self):
        self.assertEqual(
            self.category(
                "Ищем 3D-аниматора, нужна музыка для видео"
            ),
            "adjacent_opportunity",
        )

    def test_editor_only_is_not_adjacent(self):
        self.assertEqual(
            self.category("Ищем монтажера обучающих видео"),
            "irrelevant",
        )

    # Партнёрство
    def test_explicit_partner_request(self):
        self.assertEqual(
            self.category("Ищем партнера для постоянного сотрудничества"),
            "partner",
        )

    def test_explicit_collaboration(self):
        self.assertEqual(
            self.category(
                "Мы открыты к сотрудничеству с аудиоподрядчиками"
            ),
            "partner",
        )

    def test_production_company_candidate(self):
        self.assertEqual(
            self.category(
                "Видеопродакшн, своя команда. Открыты к сотрудничеству."
            ),
            "partner_candidate",
        )

    def test_team_candidate(self):
        self.assertEqual(
            self.category(
                "Я оператор-постановщик, у меня своя команда"
            ),
            "partner_candidate",
        )

    def test_producer_seeking_job(self):
        self.assertEqual(
            self.category("Я продюсер, ищу проекты и работу"),
            "irrelevant",
        )

    # Системные и пустые сообщения
    def test_system_message(self):
        result = classify_message(
            "Добро пожаловать в группу, новый участник!"
        )
        self.assertTrue(result["system_message"])
        self.assertTrue(result["filtered"])
        self.assertEqual(result["category"], "irrelevant")

    def test_empty(self):
        self.assertEqual(self.category(""), "irrelevant")

    # Формат уведомлений и совместимость
    def test_notification_format(self):
        message = "Нужен мастеринг"
        result = classify_message(message)

        formatted = format_notification(
            message,
            result,
            author="Иван",
            link="https://t.me/a/1",
        )

        self.assertIn("[ЗАКАЗ]", formatted)
        self.assertIn("\n", formatted)
        self.assertNotIn("\\n", formatted)
        self.assertIn("https://t.me/a/1", formatted)

    def test_legacy_signature(self):
        result = classify_message(
            "Нужен мастеринг",
            author="Иван",
            source="Канал",
        )
        self.assertEqual(result["category"], "order")


if __name__ == "__main__":
    unittest.main()
