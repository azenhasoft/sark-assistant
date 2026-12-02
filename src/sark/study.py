"""Aqui ficam os comandos de estudo que posso usar mesmo com o Ollama desligado."""

import os
import re
import sqlite3
import subprocess
import sys
import unicodedata
from contextlib import closing
from pathlib import Path


HELP = "Vamos estudar · Anote sua anotação · Onde parei? · Encerrar sessão"


def open_folder(folder: Path) -> None:
    """Abre a pasta do curso no gerenciador de arquivos do sistema."""
    folder.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        os.startfile(str(folder))
    else:
        program = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.run([program, str(folder)], check=True, timeout=10)


class Study:
    """O terminal e a janela passam pela mesma rotina e consultam o mesmo banco."""

    def __init__(self, database: Path, folder: Path, opener=open_folder):
        self.database = database
        self.folder = folder.expanduser().resolve()
        self.opener = opener

    def handle(self, text: str) -> str | None:
        """Devolve None quando a frase deve seguir para a conversa normal."""
        # Normalizo o comando, mas guardo acentos e maiúsculas do que foi ditado.
        raw = re.sub(r"^sark\s*[, :]\s*", "", text.strip(), flags=re.I)
        key = unicodedata.normalize("NFKD", raw.casefold())
        key = "".join(c for c in key if not unicodedata.combining(c)).rstrip("?!.").strip()
        note = re.fullmatch(r"anote(?:\s*:\s*|\s+)(.*)", raw, flags=re.I | re.S)
        if key in {"anote", "anote:"} or (note and not note[1].strip()):
            return "O que você quer guardar? Digite Anote e, em seguida, sua frase."
        if not note and key not in {"vamos estudar", "onde parei", "encerrar sessao"}:
            return None

        # Só crio o banco quando chega um comando local. Cada curso usa sua pasta como chave.
        course = str(self.folder)
        try:
            self.database.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self.database)) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS study_sessions (course TEXT PRIMARY KEY)")
                db.execute("""CREATE TABLE IF NOT EXISTS study_notes (
                    id INTEGER PRIMARY KEY, course TEXT NOT NULL, body TEXT NOT NULL)""")
                if note:
                    db.execute("INSERT INTO study_notes(course, body) VALUES (?, ?)",
                               (course, note[1].strip()))
                    return "Anotado. Posso recuperar essa frase quando você voltar."
                if key == "encerrar sessao":
                    changed = db.execute("DELETE FROM study_sessions WHERE course = ?", (course,))
                    return "Sessão encerrada." if changed.rowcount else "Nenhuma sessão aberta."

                # O id segue a ordem de gravação, inclusive com duas notas no mesmo segundo.
                row = db.execute("SELECT body FROM study_notes WHERE course = ? ORDER BY id DESC LIMIT 1",
                                 (course,)).fetchone()
                last = f"Sua última anotação: {row[0]}" if row else "Ainda não há anotações para este curso."
                if key == "onde parei":
                    return last

                # Se o sistema recusar a abertura da pasta, não registro uma nova sessão.
                self.opener(self.folder)
                db.execute("INSERT OR IGNORE INTO study_sessions(course) VALUES (?)", (course,))
                return f"Pasta de estudos aberta. {last}"
        except (OSError, sqlite3.Error, subprocess.SubprocessError) as error:
            return f"Não consegui concluir o comando de estudo. Detalhe: {error}"
