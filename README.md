# LangChain Multi-Agent Research System

An AI-powered research assistant that searches the web, extracts detailed content, writes a structured report, and provides an independent quality critique. The project includes an interactive Streamlit dashboard and a command-line entry point.

## Features

- **Web research:** Searches recent, relevant sources with Tavily.
- **Content extraction:** Scrapes webpages and converts them into readable text.
- **Automated report writing:** Produces an introduction, key findings, conclusion, and source list.
- **Research critique:** Scores the report and lists strengths and areas for improvement.
- **Interactive dashboard:** Displays live pipeline progress, metrics, report tabs, source links, and Markdown downloads.
- **CLI mode:** Runs the complete pipeline from `main.py`.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Application runtime |
| LangChain | Agent and chain orchestration |
| Google Gemini | Search agent, writer chain, and critic chain model |
| Tavily | Web search API |
| Streamlit | Interactive web interface |
| Trafilatura / BeautifulSoup | Webpage parsing and text extraction |
| Requests | HTTP requests |
| python-dotenv | Environment variable management |

## Architecture

The research workflow contains four stages:

```text
User Topic
    |
    v
Search Agent --> Tavily Web Search
    |
    v
Reader Agent --> Web Scraper --> Readable Page Content
    |
    v
Writer Chain --> Structured Research Report
    |
    v
Critic Chain --> Score + Strengths + Improvements
```

### Project Structure

```text
.
├── app.py                  # Streamlit interface
├── main.py                 # Command-line pipeline entry point
├── requirements.txt        # Python dependencies
├── src/
│   ├── agents/
│   │   └── agents.py       # Gemini model and agent/chain definitions
│   ├── pipelines/
│   │   └── pipeline.py     # Four-stage research orchestration
│   └── tools/
│       └── tools.py        # Tavily search and webpage scraping tools
└── LICENSE
```

## Prerequisites

- Python 3.10 or newer
- A Google Gemini API key
- A Tavily API key

Get API keys from:

- [Google AI Studio](https://aistudio.google.com/)
- [Tavily](https://tavily.com/)

## Installation

### 1. Clone the repository

```powershell
git clone <repository-url>
cd Langchain-Multi-Agent-Research-System
```

### 2. Create and activate a virtual environment

```powershell
python -m venv langagent
.\langagent\Scripts\Activate.ps1
```

If PowerShell blocks script execution, allow activation for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\langagent\Scripts\Activate.ps1
```

For Command Prompt:

```bat
langagent\Scripts\activate.bat
```

For macOS/Linux:

```bash
python3 -m venv langagent
source langagent/bin/activate
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
```

`GEMINI_API_KEY` can be used as a fallback for the Gemini model where supported by the LangChain integration.

> Never commit real API keys or `.env` files to source control.

## Usage

### Run the Streamlit application

```powershell
streamlit run app.py
```

Open the local URL shown by Streamlit, enter a research topic, and start the pipeline.

The dashboard provides:

- Live search, scraping, writing, and critique progress
- Final report and critic feedback tabs
- Search and scraped-content views
- Critic score, execution time, word count, and source count
- Markdown report download

### Run from the terminal

```powershell
python main.py
```

The default topic is defined in `main.py`. Change the `topic` variable there to run a different research task.

## Environment and API Notes

- Web scraping is limited to 2,000 characters by the current tool implementation.
- Search results contain up to five Tavily results.
- The model is initialized with a low temperature to favor consistent, factual output.
- External websites and API providers may impose rate limits or availability restrictions.

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature
   ```
3. Make and test your changes.
4. Commit with a clear message.
5. Open a pull request describing the change.

Please do not include API keys, credentials, generated reports, or environment-specific virtual environment files in commits.

## License

This project is licensed under the [Apache License 2.0](LICENSE).



