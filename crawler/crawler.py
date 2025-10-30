from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass
from typing import Iterable

import requests
from bs4 import BeautifulSoup

from .robots import RobotsPolicy
from .url_utils import is_same_site, normalize_url


DEFAULT_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


@dataclass
class CrawlConfig:
    seed_url: str
    max_pages: int = 30
    rate_limit_seconds: float = 0.5
    user_agent: str = "SingleSiteCrawler/1.0"


class SingleSiteCrawler:
    def __init__(self, config: CrawlConfig, robots: RobotsPolicy | None = None) -> None:
        self.config = config
        self.robots = robots
        self._visited: set[str] = set()
        self._queue: deque[str] = deque([config.seed_url])
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": config.user_agent, **DEFAULT_HEADERS})

    def crawl(self) -> Iterable[tuple[str, str | None]]:
        pages_crawled = 0
        while self._queue and pages_crawled < self.config.max_pages:
            current_url = self._queue.popleft()
            if current_url in self._visited:
                continue
            if not is_same_site(self.config.seed_url, current_url):
                continue
            if self.robots and not self.robots.can_fetch(current_url):
                continue

            # Rate limit
            if pages_crawled > 0:
                time.sleep(self.config.rate_limit_seconds)

            title = None
            try:
                resp = self._session.get(current_url, timeout=15)
                ct = resp.headers.get("Content-Type", "")
                if resp.status_code == 200 and "text/html" in ct:
                    title, links = self._parse_html(resp.text, base_url=current_url)
                    self._enqueue_links(current_url, links)
                else:
                    links = []
            except Exception:
                links = []

            self._visited.add(current_url)
            pages_crawled += 1
            yield current_url, title

    def _enqueue_links(self, base_url: str, links: list[str]) -> None:
        for href in links:
            normalized = normalize_url(base_url, href)
            if not normalized:
                continue
            if normalized in self._visited:
                continue
            if not is_same_site(self.config.seed_url, normalized):
                continue
            if self.robots and not self.robots.can_fetch(normalized):
                continue
            self._queue.append(normalized)

    @staticmethod
    def _parse_html(html: str, base_url: str) -> tuple[str | None, list[str]]:
        soup = BeautifulSoup(html, "html.parser")
        title_tag = soup.find("title")
        title_text = title_tag.get_text(strip=True) if title_tag else None
        links = [a.get("href") for a in soup.find_all("a") if a.get("href")]
        return title_text, links


def crawl_site(config: CrawlConfig, robots: RobotsPolicy | None) -> Iterable[tuple[str, str | None]]:
    crawler = SingleSiteCrawler(config=config, robots=robots)
    return crawler.crawl()


