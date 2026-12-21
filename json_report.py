import json

from crawl import PageData


def write_json_report(
    page_data: dict[str, PageData],
    filename: str = "report.json",
) -> None:
    """Write collected page data to a JSON file sorted by URL."""

    pages = sorted(page_data.values(), key=lambda page: page["url"])

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(pages, file, indent=2)