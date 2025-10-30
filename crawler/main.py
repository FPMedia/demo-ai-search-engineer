from __future__ import annotations

import argparse
from typing import Optional

from .crawler import CrawlConfig, crawl_site
from .robots import load_robots


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Single-site web crawler demo")
    parser.add_argument("--seed", required=True, help="Seed URL, e.g. https://example.com")
    parser.add_argument("--max-pages", type=int, default=30, help="Maximum pages to crawl")
    parser.add_argument("--rate-limit", type=float, default=0.5, help="Seconds between requests")
    parser.add_argument(
        "--user-agent",
        default="SingleSiteCrawler/1.0",
        help="User agent for HTTP requests and robots.txt",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    config = CrawlConfig(
        seed_url=args.seed,
        max_pages=args.max_pages,
        rate_limit_seconds=args.rate_limit,
        user_agent=args.user_agent,
    )
    robots = load_robots(config.seed_url, config.user_agent)

    for url, title in crawl_site(config, robots):
        if title:
            print(f"Visited: {url} | Title: {title}")
        else:
            print(f"Visited: {url}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


