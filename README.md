# Sark

Chamei o assistente de **Sark** por causa de *Tron*. Quem conhece o filme vai entender o vermelho na janela e a saudação de entrada. O nome também ganhou uma leitura própria no projeto: Sistema de Assistência e Raciocínio com Kernel.

A primeira tarefa é bem cotidiana. Parei no exercício 4, fechei o computador e amanhã quero começar dali. Escrevo uma frase no Sark e ele guarda o ponto de retomada junto da pasta daquele curso. Para conversar sobre programação ou outro assunto, uso o terminal com Ollama.

## Comece pela janela de estudos

No Windows, instale o Python 3.11 ou superior com Tcl/Tk. Abra o PowerShell na pasta em que quer guardar o projeto e rode:

```powershell
git clone https://github.com/azenhasoft/sark-assistant.git
cd sark-assistant
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\sark-estudos.exe
```

No Linux ou macOS, depois de clonar e entrar na pasta, use `python3 -m venv .venv`, `.venv/bin/python -m pip install -e .` e `.venv/bin/sark-estudos`. A janela precisa de uma sessão gráfica e de Tkinter. No Linux, a abertura de pastas usa `xdg-open`.

| Digite | O que acontece |
| --- | --- |
| Vamos estudar | Abre a pasta do curso e mostra a última anotação, se houver. |
| Anote: refazer o exercício 4 | Salva a frase no SQLite. Pode anotar mesmo com a sessão encerrada. |
| Onde parei? | Recupera a última frase salva para esse curso. |
| Encerrar sessão | Marca a sessão como encerrada. A janela continua aberta. |

Faça um teste: anote algo, feche a janela, abra de novo e digite **Onde parei?**. A conversa na tela começa vazia. A anotação volta do banco de dados.

Por padrão, o Sark cria a pasta `Sark/Estudos` no seu diretório de usuário quando você inicia os estudos. Para usar o material que já tem, defina a pasta antes de abrir o aplicativo:

```powershell
$env:SARK_STUDY_FOLDER = "D:\Cursos\Python"
.\.venv\Scripts\sark-estudos.exe
```

O caminho identifica o curso. Se você trocar de pasta, o Sark passa a consultar as notas daquela pasta. As anotações ficam em `~/.sark/memory.sqlite3`. Para fazer uma cópia, feche o Sark e copie esse arquivo.

## Conversa pelo terminal

### Requisitos

- Python 3.11 ou superior.
- Ollama instalado e em execução para usar o modelo local: https://ollama.com/download
- Espaço em disco e memória suficientes para o modelo escolhido.

O SARK usa a biblioteca padrão do Python para se comunicar com o Ollama. Não precisa de chave de API nem de dependências Python adicionais.

### Instalação do modo de conversa

Clone o repositório e, na pasta do projeto, crie um ambiente virtual:

    python -m venv .venv

Ative o ambiente e instale o SARK:

    # Linux/macOS
    source .venv/bin/activate
    pip install -e .

    # Windows PowerShell
    .venv\Scripts\Activate.ps1
    pip install -e .

No Ollama, baixe o modelo inicial:

    ollama pull qwen3:4b

O tamanho do download não representa a memória total necessária para executar o modelo. O desempenho depende do computador. Se essa variante ficar pesada, altere SARK_MODEL para uma variante menor compatível.

## Configuração e execução

O SARK lê as configurações das variáveis de ambiente do sistema. O arquivo .env.example serve como referência; ele ainda não é carregado automaticamente.

Linux/macOS:

    export SARK_PROVIDER=ollama
    export SARK_MODEL=qwen3:4b
    export SARK_OLLAMA_BASE_URL=http://localhost:11434
    sark

Windows PowerShell:

    $env:SARK_PROVIDER = "ollama"
    $env:SARK_MODEL = "qwen3:4b"
    $env:SARK_OLLAMA_BASE_URL = "http://localhost:11434"
    sark

Para abrir a interface sem um modelo:

    # Linux/macOS
    SARK_PROVIDER=demo sark

No PowerShell, use:

    $env:SARK_PROVIDER = "demo"
    sark

Também é possível iniciar sem instalar o comando:

    python -m sark

Comandos disponíveis:

- /help: mostra os comandos.
- /about: mostra a identidade e o estado do projeto.
- /quit: encerra a sessão.

## Configurações

| Variável | Padrão | Uso |
| --- | --- | --- |
| SARK_PROVIDER | ollama | ollama ou demo. |
| SARK_MODEL | qwen3:4b | Nome do modelo já baixado no Ollama. |
| SARK_OLLAMA_BASE_URL | http://localhost:11434 | Endereço local do Ollama. |
| SARK_OLLAMA_TIMEOUT_SECONDS | 300 | Tempo máximo de espera pela resposta. |
| SARK_DATABASE_PATH | ~/.sark/memory.sqlite3 | Arquivo SQLite usado pelas anotações e sessões. |
| SARK_STUDY_FOLDER | ~/Sark/Estudos | Pasta do curso atual. |

## Estrutura

    src/sark/
      cli.py                 Interface de terminal
      study.py               Comandos, pasta do curso e retomada em SQLite
      desktop.py             Janela de estudos em Tkinter
      assistant.py           Histórico e orquestração da conversa
      config.py              Configuração via ambiente
      persona.py             Identidade e limites do SARK
      providers/              Integrações de modelo
      memory/                 Persistência local em desenvolvimento
      tools/                  Ferramentas autorizadas
      safety/                 Confirmações e limites de ação
    docs/
      PRODUCT.md              Objetivos e capacidades
      ARCHITECTURE.md         Componentes e fluxo
      ROADMAP.md              Etapas de desenvolvimento
      SECURITY.md             Privacidade e segurança
      CODE_STYLE.md           Convenção de comentários

## Segurança e privacidade

O modelo configurado neste protótipo roda no Ollama local. O SARK não executa comandos arbitrários gerados pelo modelo. Os comandos de estudo são tratados localmente antes de qualquer chamada ao modelo. Ações que alterem dados ou afetem serviços externos deverão pedir confirmação quando forem implementadas.

Leia docs/SECURITY.md antes de adicionar integrações.

## Como conferir o código

Com o ambiente virtual ativo e o pacote instalado, rode `python -m unittest discover -s tests -v`. Os testes usam uma pasta temporária. Para acompanhar um comando, comece por `Study.handle` em `src/sark/study.py`. Depois veja como o terminal e a janela usam a resposta.

## Contribuição e licença

O projeto está aberto a sugestões. Consulte CONTRIBUTING.md e docs/CODE_STYLE.md.

A licença ainda não foi definida. Vamos escolhê-la antes de permitir reutilização pública do código.
