import socket
import ipaddress
from urllib.parse import urljoin, urlparse
from langchain.tools import tool

MAX_BYTES = 2_000_000


def _check_public(url: str):
    """Refuse anything that points at this server or its private network."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("only http and https web addresses are allowed")
    for info in socket.getaddrinfo(parts.hostname, None):
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        ip = getattr(ip, "ipv4_mapped", None) or ip
        if not ip.is_global or ip.is_multicast:
            raise ValueError("private or local addresses are not allowed")


def _fetch_public(requests, url: str) -> bytes:
    headers = {"User-Agent": "Mozilla/5.0"}
    # Redirects are followed by hand so every hop gets checked
    for _ in range(5):
        _check_public(url)
        with requests.get(url, headers=headers, timeout=10,
                          allow_redirects=False, stream=True) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["location"])
                continue
            r.raise_for_status()
            body = b""
            for chunk in r.iter_content(65536):
                body += chunk
                if len(body) >= MAX_BYTES:
                    break
            return body
    raise ValueError("too many redirects")


@tool
def webpage_reader(url: str) -> str:
    """Fetch and read the text content of any public webpage URL.
    Good for reading articles, docs, blog posts, news.
    """
    try:
        import requests
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(_fetch_public(requests, url), "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        lines = [line for line in text.splitlines() if len(line.strip()) > 30]
        content = "\n".join(lines[:80])
        return content[:3000] if content else "No readable content found."
    except Exception as e:
        return f"Error fetching page: {str(e)}"


@tool
def ip_lookup(ip_address: str) -> str:
    """Look up information about an IP address.
    Returns: location, ISP, country, timezone, coordinates.
    Use 'my' to look up your own IP address.
    Example: '8.8.8.8' or 'my'
    """
    try:
        import requests

        target = "" if ip_address.strip().lower() == "my" else f"/{ip_address.strip()}"
        r = requests.get(f"https://ipapi.co{target}/json/", timeout=5)
        data = r.json()

        if "error" in data:
            return f"Error: {data.get('reason', 'Unknown IP address')}"

        return (
            f"IP: {data.get('ip')}\n"
            f"Location: {data.get('city')}, {data.get('region')}, {data.get('country_name')}\n"
            f"ISP: {data.get('org')}\n"
            f"Timezone: {data.get('timezone')}\n"
            f"Coordinates: {data.get('latitude')}, {data.get('longitude')}"
        )
    except Exception as e:
        return f"IP lookup error: {str(e)}"