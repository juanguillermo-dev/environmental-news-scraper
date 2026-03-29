# Environmental News Scraper

An automated pipeline that scrapes environmental news from specialized outlets, structures article content using GPT-4o-mini, and classifies each piece under thematic categories defined by expert-curated keyword lists. Results are exported to Excel and browsable through a local web dashboard.

---

## Overview

The project was built to systematically monitor and categorize environmental journalism across Latin America and the English-speaking world. It solves three problems in sequence:

1. **Discovery** — crawl target news sites and collect article URLs in batches
2. **Extraction** — fetch and parse the full text, author, date, and metadata of each article
3. **Structuration & categorization** — send each article to GPT-4o-mini to extract structured fields, then classify it under one or more thematic categories using keyword matching

All three stages are resumable: progress is persisted to text files after every batch, so a long run can be interrupted and continued without losing work.

---

## Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                              │
│              (orchestrates the full pipeline)               │
└──────┬──────────────┬────────────────────────┬──────────────┘
       │              │                        │
       ▼              ▼                        ▼
  Exploration     Extraction            Structuration
  (link          (article              (GPT-4o-mini)
  discovery)      content)                    │
       │              │                        │
       └──────────────┴────────────────────────┘
                            │
                            ▼
                     Categorization
                  (keyword matching per
                   thematic category)
                            │
                            ▼
                  Excel output + Web dashboard
                        (app.py)
```

### Stage 1 — Exploration
`src/scraping/utils/exploration.py`

Each scraper implements `ScraperInterface` and is called to paginate through the news site and collect article URLs. Links are saved in batches to `outputs/.../exploration/` so the process can resume if interrupted.

### Stage 2 — Extraction
`src/scraping/utils/extraction.py`

For each collected URL, the scraper fetches the full article page and extracts: title, body text, author, publication date, and the source URL. Content is saved in batches to `outputs/.../extraction/`.

### Stage 3 — Structuration
`src/structuration.py`

Each raw article is sent to `gpt-4o-mini` with a system context prompt and a user prompt that instructs the model to return a structured JSON object with normalized fields (title, summary, author, date, themes, etc.). The model is forced to return valid JSON using the `response_format: json_object` parameter.

### Stage 4 — Categorization
`src/categorization.py`

Each structured article is matched against keyword lists (one file per category). An article can belong to multiple categories. Results are exported to Excel with one sheet per category.

---

## News Sources

| Scraper | Outlet | Language | Region |
|---------|--------|----------|--------|
| `carbonbrief_scraper.py` | Carbon Brief | English | Global |
| `climatica_scraper.py` | Climática | Spanish | Latin America |
| `coveringclimatenow_scraper.py` | Covering Climate Now | English | Global |
| `desmog_scraper.py` | DeSmog | English | Global |
| `elrevelador_scraper.py` | El Revelador | Spanish | Latin America |
| `gist_scraper.py` | GIST | English | Global |
| `insideclimatenews_scraper.py` | Inside Climate News | English | USA |
| `latinclima_scraper.py` | LatinClima | Spanish | Latin America |
| `mongabay_scraper.py` | Mongabay | English/Spanish | Global |

All scrapers implement the common `ScraperInterface` defined in `scraper_interface.py`, which standardizes the `get_links()` and `get_article()` methods.

---

## Thematic Categories

Each category has an expert-curated keyword file in `src/keywords/`:

| Category | File | Description |
|----------|------|-------------|
| Cambio global y policrisis | `cambio_global_policrisis.txt` | Global climate change, systemic crises |
| Crítica sistémica | `critica_sistemica.txt` | Critique of economic and political systems |
| Cultura | `cultura.txt` | Environmental culture, art, communication |
| Descarbonización | `descarbonizacion.txt` | Energy transition, net zero, renewables |
| Justicia ambiental y climática | `justicia_ambiental_climatica.txt` | Climate justice, equity, vulnerable communities |
| Transiciones y transformaciones | `transiciones_transformaciones.txt` | Social and economic transitions |

---

## Tech Stack

| | |
|---|---|
| Language | Python 3 |
| AI / LLM | OpenAI API (`gpt-4o-mini`) |
| Web scraping | `requests`, `BeautifulSoup4` |
| Data processing | `pandas` |
| Web dashboard | Flask + Jinja2 (HTML/CSS) |
| Output format | Excel (`.xlsx`) |
| Config | `python-dotenv` |

---

## Project Structure

```
environmental-news-scraper/
├── src/
│   ├── scraping/
│   │   ├── scrapers/               # One scraper per news outlet
│   │   │   ├── scraper_interface.py
│   │   │   ├── carbonbrief_scraper.py
│   │   │   ├── climatica_scraper.py
│   │   │   ├── coveringclimatenow_scraper.py
│   │   │   ├── desmog_scraper.py
│   │   │   ├── driver.py
│   │   │   ├── elrevelador_scraper.py
│   │   │   ├── gist_scraper.py
│   │   │   ├── insideclimatenews_scraper.py
│   │   │   ├── latinclima_scraper.py
│   │   │   └── mongabay_scraper.py
│   │   └── utils/
│   │       ├── exploration.py      # Link discovery & batching
│   │       ├── extraction.py       # Article content extraction
│   │       ├── export_json_to_df.py
│   │       ├── keywords.py         # Keyword file loader
│   │       ├── log_message.py      # Timestamped logging utility
│   │       ├── sibling_folder.py   # Path resolution helper
│   │       └── split_excel.py      # DataFrame chunking for Excel
│   ├── keywords/                   # Keyword lists per category
│   │   ├── cambio_global_policrisis.txt
│   │   ├── critica_sistemica.txt
│   │   ├── cultura.txt
│   │   ├── descarbonizacion.txt
│   │   ├── justicia_ambiental_climatica.txt
│   │   └── transiciones_transformaciones.txt
│   ├── prompts/                    # GPT prompt templates
│   │   ├── context_noticia.txt     # System prompt (context)
│   │   └── prompt_simple.txt       # User prompt template
│   ├── outputs/                    # Run outputs (Excel, progress)
│   ├── categorization.py           # Keyword-based classification
│   └── structuration.py            # GPT-4o-mini structuring
├── templates/
│   └── index.html                  # Web dashboard UI
├── main.py                         # Pipeline entry point
├── app.py                          # Flask web dashboard
├── .env                            # API keys (not committed)
└── .gitignore
```

---

## Getting Started

### 1. Clone and install dependencies

```bash
git clone https://github.com/juanguillermo-dev/environmental-news-scraper.git
cd environmental-news-scraper
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-...
```

### 3. Run the pipeline

```bash
python main.py
```

The pipeline will run all scrapers sequentially, extract article content, send each article to GPT-4o-mini for structuring, classify it by keyword, and export the results to Excel in `src/outputs/`.

### 4. Launch the web dashboard

```bash
python app.py
```

Open `http://localhost:5000` to browse the categorized articles through the web interface.

---

## Resumability

The pipeline is designed to handle interruptions gracefully. After each batch of articles is processed, progress is written to a `.txt` file. On the next run, already-processed batches are skipped automatically. This is especially important for large scraping runs with hundreds of batches.

---

## Output

- **Excel files** — one per category, with structured article fields as columns
- **Web dashboard** — browse articles by category, source, and date with a clean environmental-themed UI
- **Progress logs** — timestamped `.log` files per run for debugging

---

## Notes

- The `outputs/` and `src/outputs/` directories contain runtime artifacts and are excluded from version control via `.gitignore`
- The `driver.py` module handles sites that require JavaScript rendering
- Keyword matching is case-insensitive and applied to the full structured article text