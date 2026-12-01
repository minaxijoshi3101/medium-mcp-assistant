# Medium MCP Assistant

A local AI assistant for exploring articles from a Medium profile. The Python MCP server reads the profile's RSS feed, and a Streamlit chat interface uses an Ollama-hosted Qwen model to search and answer questions about the available articles.

## Features

- List recent articles with their titles, links, and publication dates.
- Search article titles, summaries, and content available in the RSS feed.
- Read the RSS content available for a specific article.
- Use MCP tools from a local Streamlit chat interface.
- Run the language model locally through Ollama.

## Requirements

- Python 3.10 or later
- [Ollama](https://ollama.com/) installed and running
- The `qwen2.5:7b` model available in Ollama
- Network access to `medium.com` to retrieve the RSS feed

## Setup

Open a terminal in the project directory.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen2.5:7b
```

If PowerShell prevents virtual-environment activation, use the Python executable in the environment directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ollama pull qwen2.5:7b
```

Ollama must be running before you ask the assistant a question. If it is not already running as a service, start it in a separate terminal:

```bash
ollama serve
```

## Run the chat app

From the project directory, with the Python environment activated, run:

```bash
streamlit run app.py
```

Streamlit prints a local URL in the terminal; open it in your browser to use the chat. The app launches `server.py` as an MCP subprocess when it needs to discover or call tools, so you do not need to start the MCP server separately.

## MCP tools

The server exposes these tools:

| Tool | Purpose |
| --- | --- |
| `list_articles(limit=10)` | List the latest articles in the feed. `limit` must be between 1 and 30. |
| `search_articles(query)` | Search titles, summaries, and RSS content for a keyword or phrase. |
| `read_article(url)` | Return the available RSS content for an article URL from the feed. |

The server uses the RSS URL configured by `MEDIUM_RSS_URL` in `server.py`. Update that constant if you want to use a different Medium profile or feed.

## Project files

- `server.py` — MCP server, RSS retrieval, article parsing, and tools.
- `client.py` — MCP subprocess configuration and conversion of MCP tools to Ollama's tool format.
- `agent.py` — Ollama chat and MCP tool-calling workflow.
- `app.py` — Streamlit chat interface.
- `requirements.txt` — Python dependencies.

## RSS feed limitations

The server reads articles exposed by the configured Medium RSS feed; it does not crawl Medium or retrieve content unavailable through that feed. The feed is capped at 100 entries per fetch, and article bodies can be partial or absent. Search and article reading therefore only work with the articles and text available in the feed. Article reading accepts Medium URLs and matches them against entries in the current feed.

## Troubleshooting

- **Ollama connection errors:** Make sure Ollama is installed and running, then check that `qwen2.5:7b` is available with `ollama list`.
- **MCP or Python import errors:** Activate the project environment and install dependencies with `python -m pip install -r requirements.txt`.
- **No articles returned or RSS errors:** Check network access and confirm that `MEDIUM_RSS_URL` in `server.py` points to a valid, reachable RSS feed.
- **An article is missing or incomplete:** It may not be included in the feed, or Medium may not expose its full content through RSS.
