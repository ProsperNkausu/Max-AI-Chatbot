from urllib.parse import parse_qs, quote_plus, unquote, urlparse

import requests
from bs4 import BeautifulSoup


class SearchClient:
    def __init__(self, timeout=8, max_results=5):
        self.timeout = timeout
        self.max_results = max_results

    def search(self, query):
        if not query:
            return []

        url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        }

        try:
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException:
            return []

        soup = BeautifulSoup(response.text, "html.parser")
        results = []

        for result in soup.select(".result"):
            title_node = result.select_one(".result__title a")
            snippet_node = result.select_one(".result__snippet")

            if not title_node:
                continue

            title = title_node.get_text(" ", strip=True)
            link = self._clean_url(title_node.get("href", "").strip())
            snippet = snippet_node.get_text(" ", strip=True) if snippet_node else ""

            if title and link:
                results.append({"title": title, "url": link, "snippet": snippet})

            if len(results) >= self.max_results:
                break

        return results

    def _clean_url(self, url):
        if not url:
            return ""

        parsed = urlparse(url)
        query = parse_qs(parsed.query)

        if "uddg" in query:
            return unquote(query["uddg"][0])

        if parsed.scheme:
            return url

        return f"https://duckduckgo.com{url}"
