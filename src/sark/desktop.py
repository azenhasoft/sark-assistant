"""Minha janela de estudos. O terminal continua disponível para conversar com o modelo."""

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from sark.config import Settings
from sark.study import HELP, Study


def main() -> None:
    """Monta a janela e liga os atalhos aos mesmos comandos usados no terminal."""
    settings = Settings.from_environment()
    study = Study(settings.database_path, settings.study_folder)
    root = tk.Tk()
    root.title("Sark • Estudos")
    root.geometry("720x480")
    root.minsize(460, 320)
    dark, paper, red = "#17171a", "#eee9e7", "#ff625d"
    root.configure(bg=dark)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(2, weight=1)

    # Um traço vermelho marca o cabeçalho. Deixo o restante da janela para a leitura.
    tk.Label(root, text="SARK   /   ESTUDOS", bg=dark, fg=red,
             font=("TkDefaultFont", 18, "bold")).grid(row=0, sticky="w", padx=16, pady=10)
    tk.Frame(root, bg=red, height=2).grid(row=1, sticky="ew")
    history = ScrolledText(root, wrap="word", bg="#101012", fg=paper,
                           padx=12, pady=10, state="disabled")
    history.grid(row=2, sticky="nsew", padx=12, pady=10)

    def show(line: str) -> None:
        history.configure(state="normal")
        history.insert("end", line + "\n\n")
        history.configure(state="disabled")
        history.see("end")

    def send(text: str) -> None:
        if text.strip():
            show("Você › " + text)
            show("Sark › " + (study.handle(text) or "Nesta janela, use um comando de estudo. " + HELP))

    # Os atalhos preservam o rascunho de quem começou a escrever uma anotação.
    buttons = tk.Frame(root, bg=dark)
    buttons.grid(row=3, sticky="w", padx=12)
    for label in ("Vamos estudar", "Onde parei?", "Encerrar sessão"):
        tk.Button(buttons, text=label, command=lambda cmd=label: send(cmd)).pack(side="left")

    bar = tk.Frame(root, bg=dark)
    bar.grid(row=4, sticky="ew", padx=12, pady=12)
    entry = tk.Entry(bar, bg="#26262a", fg=paper, insertbackground=paper)
    entry.pack(side="left", fill="x", expand=True, ipady=6)

    def submit(event=None) -> None:
        text = entry.get()
        entry.delete(0, "end")
        send(text)
        entry.focus_set()

    entry.bind("<Return>", submit)
    tk.Button(bar, text="Enviar", command=submit).pack(side="left")
    show("Bem-vindo à Grade, usuário. Para guardar uma nota, escreva Anote e a sua frase.")
    entry.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
