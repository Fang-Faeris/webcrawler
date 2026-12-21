import asyncio
import sys

from crawl import crawl_site_async
from json_report import write_json_report


async def main() -> None:
    if len(sys.argv) != 4:
        print("Usage: main.py <base_url> <max_concurrency> <max_pages>")
        sys.exit(1)

    base_url = sys.argv[1]

    try:
        max_concurrency = int(sys.argv[2])
        max_pages = int(sys.argv[3])
    except ValueError:
        print("Concurrency and page limits must be integers.")
        sys.exit(1)

    if max_concurrency <= 0 or max_pages <= 0:
        print("Concurrency and page limits must be greater than zero.")
        sys.exit(1)

    print(f"Starting async crawl of: {base_url}")

    page_data = await crawl_site_async(
        base_url, max_concurrency, max_pages
    )

    write_json_report(page_data)
    sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())