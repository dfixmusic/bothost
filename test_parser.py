
# -*- coding: utf-8 -*-

import unittest

from dfix_parser import VERSION, classify_message, format_notification


class TestDFixParser(unittest.TestCase):

    def test_version(self):
        self.assertEqual(VERSION, "0.2.0")

    # --------------------------------------------------------
    # DIRECT ORDERS
    # --------------------------------------------------------

    def test_sound_engineer_order(self):
        result = classify_message(
            "Ищем звукорежиссера на проект"
        )
        self.assertEqual(result["category"], "order")

    def test_sound_design_order(self):
        result = classify_message(
            "Ищем специалиста по саунд-дизайну для рекламного ролика"
        )
        self.assertEqual(result["category"], "order")

    def test_dialogue_cleanup_order(self):
        result = classify_message(
            "Ищем специалиста для чистки диалогов фильма"
        )
        self.assertEqual(result["category"], "order")

    def test_audio_post_order(self):
        result = classify_message(
            "We need an audio post production engineer"
        )
        self.assertEqual(result["category"], "order")

    def test_audio_sync_recovery_order(self):
        result = classify_message(
            "Ищем звукорежиссёра постпродакшна "
            "для восстановления синхронизации и дорожек"
        )
        self.assertEqual(result["category"], "order")
        self.assertIn("audio_sync", result["services"])
        self.assertIn("audio_post", result["services"])
        self.assertGreaterEqual(result["score"], 75)

    # --------------------------------------------------------
    # SELF PROMOTION
    # --------------------------------------------------------

    def test_sound_engineer_self_promo(self):
        result = classify_message(
            "Я звукорежиссер, предлагаю свои услуги"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_editor_self_promo(self):
        result = classify_message(
            "Я монтажер, предлагаю услуги по монтажу "
            "и чистке звука"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_job_seeking(self):
        result = classify_message(
            "Ищу проекты и работу звукорежиссером"
        )
        self.assertEqual(result["category"], "irrelevant")

    # --------------------------------------------------------
    # INFORMATIONAL MESSAGES
    # --------------------------------------------------------

    def test_mastering_mention_is_not_order(self):
        result = classify_message(
            "Рассказываю о мастеринге и сведении музыки"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_audio_keyword_alone_is_not_order(self):
        result = classify_message(
            "Звукорежиссура, фоли, саунд-дизайн и мастеринг"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_course_is_not_order(self):
        result = classify_message(
            "Открыт курс по звукорежиссуре и саунд-дизайну"
        )
        self.assertEqual(result["category"], "irrelevant")

    # --------------------------------------------------------
    # OTHER PROFESSIONS
    # --------------------------------------------------------

    def test_video_editor_search(self):
        result = classify_message(
            "Ищем видеомонтажера для рекламного проекта"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_smm_search(self):
        result = classify_message(
            "Ищем SMM-специалиста для ведения проекта"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_casting_is_not_audio_order(self):
        result = classify_message(
            "Для короткого метра ищем актеров дубляжа"
        )
        self.assertEqual(result["category"], "irrelevant")

    def test_editor_with_voiceover_is_adjacent(self):
        result = classify_message(
            "Ищем AI-аниматора для создания 10 роликов "
            "с voiceover"
        )
        self.assertEqual(
            result["category"],
            "adjacent_opportunity"
        )

    def test_animation_with_music_is_adjacent(self):
        result = classify_message(
            "Ищем 3D-аниматора для создания видео "
            "с музыкой"
        )
        self.assertEqual(
            result["category"],
            "adjacent_opportunity"
        )

    # --------------------------------------------------------
    # PARTNERS
    # --------------------------------------------------------

    def test_direct_audio_partner_request(self):
        result = classify_message(
            "Ищем аудиоподрядчика для постоянного сотрудничества"
        )
        self.assertEqual(result["category"], "partner")

    def test_explicit_audio_collaboration(self):
        result = classify_message(
            "Мы открыты к сотрудничеству с аудиоподрядчиками"
        )
        self.assertEqual(result["category"], "partner")

    def test_production_company_candidate(self):
        result = classify_message(
            "Мы видеопродакшн полного цикла, "
            "открыты к сотрудничеству"
        )
        self.assertEqual(
            result["category"],
            "partner_candidate"
        )

    def test_team_candidate(self):
        result = classify_message(
            "Я оператор-постановщик, у меня своя команда"
        )
        self.assertEqual(
            result["category"],
            "partner_candidate"
        )

    def test_producer_seeking_job_is_irrelevant(self):
        result = classify_message(
            "Я продюсер, ищу проекты и работу"
        )
        self.assertEqual(result["category"], "irrelevant")

    # --------------------------------------------------------
    # SYSTEM / EMPTY
    # --------------------------------------------------------

    def test_system_welcome(self):
        result = classify_message(
            "Добро пожаловать в нашу группу"
        )
        self.assertEqual(result["category"], "irrelevant")
        self.assertTrue(result["system_message"])

    def test_empty_message(self):
        result = classify_message("")
        self.assertEqual(result["category"], "irrelevant")

    # --------------------------------------------------------
    # NOTIFICATION
    # --------------------------------------------------------

    def test_notification_format(self):
        message = "Ищем звукорежиссера на проект"
        result = classify_message(message)

        notification = format_notification(
            message,
            result,
            author="Тест",
            source="Тестовый канал",
            link="https://t.me/example/1",
        )

        self.assertIn("ЗАКАЗ", notification)
        self.assertIn("Тест", notification)
        self.assertIn("Тестовый канал", notification)
        self.assertIn(message, notification)
        self.assertIn("https://t.me/example/1", notification)


if __name__ == "__main__":
    unittest.main(verbosity=2)
