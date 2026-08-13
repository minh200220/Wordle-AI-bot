# AI Wordle Agent

An AI agent that plays Wordle for you. A **LangChain** agent powered by **Google Gemini** submits guesses to a live Wordle API, reads the feedback, and keeps going until it solves the word or runs out of tries. A **Streamlit** UI lets you watch each guess appear in real time.

## Features

- **Agent-driven gameplay** — Gemini reasons through each guess using `correct`, `present`, and `absent` feedback
- **Real Wordle API** — guesses are validated against [wordle.votee.dev](https://wordle.votee.dev:8000), not mocked locally
- **Live streaming UI** — tiles update guess-by-guess as the agent plays
- **Optional LangSmith tracing** — debug agent runs in the LangSmith dashboard

## How it works

```
User clicks "Start AI"
        │
        ▼
  main_ui.py (Streamlit)
        │
        ▼
  run_wordle_stream() in wordle.py
        │
        ├──► Gemini decides a 5-letter guess
        │
        ├──► guess_word tool → Wordle API
        │
        └──► yields events → UI renders colored tiles
```

| File | Role |
|------|------|
| `wordle.py` | Agent, `guess_word` tool, API calls, event stream |
| `main_ui.py` | Streamlit app — board, tiles, start button |

## Prerequisites

- Python **3.14+**
- A [Google AI API key](https://aistudio.google.com/apikey)
- (Optional) A [LangSmith](https://smith.langchain.com/) account for tracing

## Setup

1. **Clone and enter the project**

   ```bash
   git clone <your-repo-url>
   cd wordle-test
   ```

2. **Create a virtual environment and install dependencies**

   ```bash
   uv sync
   ```

   Or with pip:

   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -e .
   ```

3. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set at least `GOOGLE_API_KEY`.

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes | Google Gemini API key |
| `LANGSMITH_TRACING` | No | Set to `true` to enable tracing |
| `LANGSMITH_API_KEY` | No | LangSmith API key |
| `LANGSMITH_PROJECT` | No | Project name in LangSmith (default: `Wordle`) |
| `LANGSMITH_ENDPOINT` | No | LangSmith API endpoint |
| `PYTHONPATH` | No | Leave empty unless your editor needs it |

## Usage

### Streamlit UI (recommended)

```bash
streamlit run main_ui.py
```

Open the URL in your browser, click **Start AI**, and watch the agent play.

### CLI (debug)

```bash
python wordle.py
```

Prints each streamed event (`guess` and `agent_result`) to the terminal.

## Tile colors

The UI matches standard Wordle styling:

| Result | Color | Meaning |
|--------|-------|---------|
| `correct` | Green (`#538d4e`) | Letter is in the right spot |
| `present` | Yellow (`#b59f3b`) | Letter is in the word, wrong spot |
| `absent` | Gray (`#3a3a3c`) | Letter is not in the word |

## Project structure

```
wordle-test/
├── wordle.py       # LangChain agent + Wordle API tool
├── main_ui.py      # Streamlit front end
├── pyproject.toml  # Dependencies
├── .env.example    # Environment variable template
└── README.md
```

## Changing the target word

The hidden word is set in the API URL inside `wordle.py`:

```python
"https://wordle.votee.dev:8000/word/chair"
```

Replace `chair` with any supported 5-letter word slug to play a different puzzle.

## License

MIT — use it, fork it, learn from it.
