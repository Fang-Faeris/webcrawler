import json

def write_json_report(page_data, filename="report.json"):
    # page_data is the dictionary returned by crawl_site_async
    # filename is the name of the JSON file to create
    # Convert page_data.values() to a sorted list (sort by "url")
    pages = sorted(page_data.values(), key=lambda p: p["url"])


    # Write the list to a JSON file using json.dump with indent=2
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2)

