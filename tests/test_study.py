"""Confiro a retomada com um banco temporário, sem abrir janelas durante o teste."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from sark.study import Study


class StudyTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.db = base / "sark.sqlite3"
        self.course = base / "Curso"
        self.open = Mock()
        self.study = Study(self.db, self.course, self.open)

    def test_resume_after_restart(self):
        self.study.handle("Sark, vamos estudar!")
        self.open.assert_called_once_with(self.course)
        self.study.handle("Anote capítulo 1")
        self.study.handle("Anote: Refazer o exercício 4.")
        self.assertEqual(self.study.handle("Encerrar sessao"), "Sessão encerrada.")
        reopened = Study(self.db, self.course, self.open)
        self.assertIn("Refazer o exercício 4.", reopened.handle("Onde parei?"))
        self.assertIn("Refazer o exercício 4.", reopened.handle("Vamos estudar"))

    def test_separate_courses(self):
        self.study.handle("Anote meu exemplo")
        other = Study(self.db, self.course / "Outro", self.open)
        self.assertIn("Ainda não há", other.handle("Onde parei?"))

    def test_unrelated_text_does_not_create_database(self):
        self.assertIsNone(self.study.handle("Explique Python"))
        self.assertIn("O que", self.study.handle("Anote:"))
        self.assertFalse(self.db.exists())

    def test_failed_open_keeps_session_closed(self):
        self.open.side_effect = OSError("pasta indisponível")
        self.assertIn("pasta indisponível", self.study.handle("Vamos estudar"))
        self.assertIn("Nenhuma sessão", self.study.handle("Encerrar sessão"))
