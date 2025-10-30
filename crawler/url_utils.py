from urllib.parse import urlparse, urljoin, urldefrag


def normalize_url(base_url: str, href: str) -> str | None:
    """Resolve, strip fragments, and return absolute URL; return None if invalid.

    - Resolves relative links against base_url
    - Removes URL fragments
    - Requires http or https scheme
    """
    if not href:
        return None

    absolute = urljoin(base_url, href)
    absolute, _ = urldefrag(absolute)

    parsed = urlparse(absolute)
    if parsed.scheme not in ("http", "https"):
        return None
    if not parsed.netloc:
        return None
    return absolute


def is_same_site(seed_url: str, candidate_url: str) -> bool:
    """Return True if candidate_url has the same hostname as seed_url."""
    a = urlparse(seed_url)
    b = urlparse(candidate_url)
    return a.hostname == b.hostname


