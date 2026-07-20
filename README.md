# Google Search Agent

A polished, conversational web app that answers questions with the help of live Google Search. It combines a Groq-hosted LLM with Serper search results and preserves context throughout each chat session.

Built with Streamlit, LangChain, and LangGraph.

## Features

- Search-aware answers grounded in Google results via Serper
- Chat interface with in-session conversation memory
- Selectable Groq models and adjustable temperature
- One-click example questions to get started quickly
- **New chat** control that clears both the visible conversation and its agent thread
- Helpful warning when required API keys are missing

## Tech stack

| Area | Technology |
| --- | --- |
| UI | [Streamlit](https://streamlit.io/) |
| Agent orchestration & memory | [LangChain](https://python.langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/) |
| LLM inference | [Groq](https://groq.com/) |
| Web search | [Serper](https://serper.dev/) |

## Prerequisites

- Python 3.10 or newer
- A [Groq API key](https://console.groq.com/keys)
- A [Serper API key](https://serper.dev/api-key)

## Getting started

1. Clone this repository and open its directory.

   ```bash
   git clone <your-repository-url>
   cd google-search-agent
   ```

2. Create and activate a virtual environment.

   ```bash
   python -m venv env
   # Windows PowerShell
   .\env\Scripts\Activate.ps1

   # macOS/Linux
   source env/bin/activate
   ```

3. Install the dependencies.

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root.

   ```env
   GROQ_API_KEY=your_groq_api_key
   SERPER_API_KEY=your_serper_api_key
   ```

5. Launch the app.

   ```bash
   streamlit run app.py
   ```

   Streamlit will print a local URL, usually `http://localhost:8501`.

## How to use it

1. Choose a model and temperature from the sidebar.
2. Enter a question, or select one of the starter prompts.
3. The agent searches the web when needed and returns its response in the chat.
4. Select **New chat** to start a fresh conversation with a new memory thread.

The app currently offers these Groq model options:

- `openai/gpt-oss-20b`
- `openai/gpt-oss-120b`
- `llama-3.3-70b-versatile`

## Project structure

```text
google-search-agent/
|-- app.py             # Streamlit UI and search-agent workflow
|-- requirements.txt   # Python dependencies
|-- .env               # Local API keys (create locally; never commit)
`-- README.md
```

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `GROQ_API_KEY` | Yes | Authenticates requests to Groq models. |
| `SERPER_API_KEY` | Yes | Enables Google Search through the Serper API. |

## Security notes

- Keep `.env` private. It is already excluded from Git by `.gitignore`.
- Never paste API keys into source files, issues, or commits.
- Search results and model responses can be imperfect; verify important or sensitive information with trusted sources.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| The app warns about missing keys | Confirm `.env` is in the project root and both variables have values. Restart Streamlit after editing it. |
| `streamlit` is not recognized | Activate the virtual environment, then reinstall dependencies with `pip install -r requirements.txt`. |
| Search or model request fails | Verify the respective key is valid and has available service quota. |
| Import errors | Use a supported Python version and rerun `pip install -r requirements.txt`. |

## License

No license has been specified for this project yet. Add a `LICENSE` file before distributing or reusing the code under defined terms.
