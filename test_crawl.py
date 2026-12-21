import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from crawl import (
    AsyncCrawler,
    extract_page_data,
    get_first_paragraph_from_html,
    get_heading_from_html,
    get_images_from_html,
    get_urls_from_html,
    normalize_url,
)
from main import main


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_http(self):
        input_url = "http://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_with_trailing_slash(self):
        input_url = "https://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_no_path(self):
        input_url = "https://www.boot.dev"
        actual = normalize_url(input_url)
        expected = "www.boot.dev"
        self.assertEqual(actual, expected)

    def test_long_path(self):
        input_url = "https://www.boot.dev/blog/path/to/resource"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path/to/resource"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_multiple_headings(self):
        input_body = (
            "<html><body><h1>First Heading</h1>"
            "<h2>Second Heading</h2></body></html>"
        )
        actual = get_heading_from_html(input_body)
        expected = "First Heading"
        self.assertEqual(actual, expected)

    def test_get_second_heading_from_html(self):
        input_body = "<html><body><h2>Second Heading</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Second Heading"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_no_heading(self):
        input_body = "<html><body><p>No heading here.</p></body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_main(self):
        input_body = """<html><body>
            <p>First paragraph.</p>
            <p>Second paragraph.</p>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "First paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_paragraph(self):
        input_body = "<html><body><h1>No paragraph here.</h1></body></html>"
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body><a href="https://crawler-test.com">'
            "<span>Boot.dev</span></a></body></html>"
        )
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body><a href="/blog">'
            "<span>Boot.dev</span></a></body></html>"
        )
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_multiple(self):
        input_url = "https://crawler-test.com"
        input_body = """
            <html><body>
                <a href="https://crawler-test.com"><span>Boot.dev</span></a>
                <a href="/blog"><span>Boot.dev Blog</span></a>
            </body></html>
        """
        actual = get_urls_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com",
            "https://crawler-test.com/blog",
        ]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_no_links(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><p>No links here.</p></body></html>"
        actual = get_urls_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative_with_trailing_slash(self):
        input_url = "https://crawler-test.com/"
        input_body = (
            '<html><body><a href="/blog">'
            "<span>Boot.dev Blog</span></a></body></html>"
        )
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative_with_leading_slash(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body><a href="blog">'
            "<span>Boot.dev Blog</span></a></body></html>"
        )
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        )
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body><img src="https://crawler-test.com/logo.png" '
            'alt="Logo"></body></html>'
        )
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_multiple(self):
        input_url = "https://crawler-test.com"
        input_body = """
            <html><body>
                <img src="https://crawler-test.com/logo.png" alt="Logo">
                <img src="/banner.png" alt="Banner">
            </body></html>
        """
        actual = get_images_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/logo.png",
            "https://crawler-test.com/banner.png",
        ]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_no_images(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><p>No images here.</p></body></html>"
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_heading(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_paragraph(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_links(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": [],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_no_images(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty_html(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body></body></html>"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_argument_parsing_no_website(self):
        with (
            patch("sys.argv", ["main.py"]),
            self.assertRaises(SystemExit) as cm,
        ):
            asyncio.run(main())

        self.assertEqual(cm.exception.code, 1)

    def test_argument_parsing_too_many_arguments(self):
        args = ["main.py", "https://example.com", "2", "20", "extra"]

        with (
            patch("sys.argv", args),
            self.assertRaises(SystemExit) as cm,
        ):
            asyncio.run(main())

        self.assertEqual(cm.exception.code, 1)

    def test_argument_parsing_valid_website(self):
        args = ["main.py", "https://example.com", "2", "20"]

        with (
            patch("sys.argv", args),
            patch("main.crawl_site_async", new_callable=AsyncMock) as mock_crawl,
            patch("main.write_json_report") as mock_report,
            self.assertRaises(SystemExit) as cm,
        ):
            mock_crawl.return_value = {}
            asyncio.run(main())

        self.assertEqual(cm.exception.code, 0)
        mock_crawl.assert_awaited_once_with("https://example.com", 2, 20)
        mock_report.assert_called_once_with({})

    def test_argument_parsing_invalid_integer(self):
        args = ["main.py", "https://example.com", "abc", "20"]

        with (
            patch("sys.argv", args),
            self.assertRaises(SystemExit) as cm,
        ):
            asyncio.run(main())

        self.assertEqual(cm.exception.code, 1)

    def test_argument_parsing_zero_concurrency(self):
        args = ["main.py", "https://example.com", "0", "20"]

        with (
            patch("sys.argv", args),
            self.assertRaises(SystemExit) as cm,
        ):
            asyncio.run(main())

        self.assertEqual(cm.exception.code, 1)

class TestAsyncCrawler(unittest.IsolatedAsyncioTestCase):
    async def test_add_new_page_visit(self):
        crawler = AsyncCrawler("https://example.com")

        result = await crawler.add_page_visit("example.com/page1")

        self.assertTrue(result)
        self.assertIn("example.com/page1", crawler.visited)

    async def test_duplicate_page_visit(self):
        crawler = AsyncCrawler("https://example.com")

        first = await crawler.add_page_visit("example.com/page1")
        second = await crawler.add_page_visit("example.com/page1")

        self.assertTrue(first)
        self.assertFalse(second)
        self.assertEqual(len(crawler.visited), 1)

    async def test_maximum_page_limit(self):
        crawler = AsyncCrawler("https://example.com", max_pages=2)

        await crawler.add_page_visit("example.com/page1")
        await crawler.add_page_visit("example.com/page2")
        result = await crawler.add_page_visit("example.com/page3")

        self.assertFalse(result)
        self.assertTrue(crawler.should_stop)
        self.assertEqual(len(crawler.visited), 2)

    async def test_concurrent_page_limit(self):
        crawler = AsyncCrawler("https://example.com", max_pages=2)

        results = await asyncio.gather(
            crawler.add_page_visit("example.com/page1"),
            crawler.add_page_visit("example.com/page2"),
            crawler.add_page_visit("example.com/page3"),
        )

        self.assertEqual(sum(results), 2)
        self.assertEqual(len(crawler.visited), 2)


if __name__ == "__main__":
    unittest.main()