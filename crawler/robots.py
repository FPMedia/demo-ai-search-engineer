from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser


@dataclass
class RobotsPolicy:
    user_agent: str
    parser: RobotFileParser

    def can_fetch(self, url: str) -> bool:
        return self.parser.can_fetch(self.user_agent, url)


def load_robots(seed_url: str, user_agent: str) -> RobotsPolicy:
    parsed = urlparse(seed_url)
    robots_url = urljoin(f"{parsed.scheme}://{parsed.netloc}", "/robots.txt")
    rp = RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
    except Exception:
        # Fail-open: if robots cannot be loaded, allow crawling.
        rp = RobotFileParser()
        rp.parse(["User-agent: *", "Allow: /"])
    return RobotsPolicy(user_agent=user_agent, parser=rp)


