# Asynchronous Web Crawler

A Python command-line application that crawls websites asynchronously, extracts structured page information from HTML, and exports the collected data to JSON for further analysis.

Built as a guided project in the [Boot.dev](https://www.boot.dev) Data Analyst learning path, this project demonstrates automated data collection and transformation of unstructured web content into a structured dataset.

## Features

- Concurrent HTTP requests using `asyncio` and `aiohttp`
- Configurable maximum concurrency and page count, with positive-integer argument validation
- Recursive link discovery filtered by the starting hostname
- URL normalization, duplicate page detection, and lock-protected page-visit limits
- HTML parsing and reusable link and image URL extraction with Beautiful Soup
- Handling of HTTP errors, network errors, and non-HTML responses
- Structured JSON export, sorted by page URL

## Technologies

- Python 3.12+
- asyncio
- aiohttp
- Beautiful Soup 4
- JSON
- unittest
- uv

## Installation

Clone the repository and install its dependencies with [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/Fang-Faeris/webcrawler.git
cd webcrawler
uv sync
```

## Usage

```bash
uv run main.py <base_url> <max_concurrency> <max_pages>
```

| Argument | Description |
|---|---|
| `base_url` | Starting website URL |
| `max_concurrency` | Maximum number of concurrent requests (positive integer) |
| `max_pages` | Maximum number of unique page URLs to visit (positive integer) |

For example, crawl up to 20 pages of a web scraping practice site with a concurrency limit of 2:

```bash
uv run main.py https://learnwebscraping.dev/practice/ecommerce/ 2 20
```

The program writes the resulting dataset to `report.json`, replacing any existing file with that name.

## Output

Each successfully collected HTML page is represented as a JSON object containing:

| Field | Description |
|---|---|
| `url` | Page URL |
| `heading` | First H1 heading, or an H2 heading if no H1 exists |
| `first_paragraph` | First paragraph within the main section when present, otherwise the first paragraph on the page |
| `outgoing_links` | Absolute URLs of links found on the page |
| `image_urls` | Absolute URLs of images found on the page |

An example record (with links shortened for readability):

```json
{
  "url": "https://learnwebscraping.dev/practice/ecommerce/",
  "heading": "Fantasy Ecommerce Catalog",
  "first_paragraph": "Browse fantasy product listings, category pages, detail pages, prices, rarity, stock labels, and specifications.",
  "outgoing_links": [
    "https://learnwebscraping.dev/practice/ecommerce/categories/"
  ],
  "image_urls": []
}
```

The repository includes a [sample report](report.json) containing 20 collected pages from the practice e-commerce website.

## Data Analytics Applications

The structured output can serve as an input for downstream analysis, including:

- Website content inventories
- Link and page structure analysis
- Text preprocessing and exploration
- Automated collection of web-based data for analytical workflows

## Repository Structure

```text
webcrawler/
├── crawl.py          # Async crawler, URL normalization, and HTML extraction
├── json_report.py     # JSON report generation
├── main.py            # Command-line entry point
├── test_crawl.py      # Unit tests
├── report.json        # Sample crawl output
├── pyproject.toml     # Project metadata and dependencies
├── uv.lock            # Dependency lockfile
├── .gitignore         # Excluded generated and local files
└── README.md
```

## Testing

```bash
uv run python -m unittest test_crawl
```

The test suite includes 37 unit tests covering:

- URL normalization and HTML data extraction
- Command-line argument validation and exit codes
- Successful asynchronous CLI execution using mocked crawler and report functions
- Duplicate page detection, page limits, and concurrent page registration

The tests run without making live HTTP requests.

## Limitations

- This crawler processes server-returned HTML; it does not execute JavaScript.
- URL normalization currently lowercases paths and does not distinguish query-string variations.
- The crawler does not automatically enforce robots.txt rules; only crawl sites where you have permission, respect site policies, and use modest concurrency.

## Project Origin

Completed as a guided Boot.dev web scraping project. The emphasis is on practical Python programming, asynchronous data collection, HTML parsing, and producing reusable structured data.
