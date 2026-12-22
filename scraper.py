import truststore
truststore.inject_into_ssl()
import urllib.request
from html.parser import HTMLParser


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(" ".join(data.split()))


def read_webpage(url):
    """Return the visible text from the start of a web page."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    request = urllib.request.Request(url, headers={"User-Agent": "DevMate/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            html = response.read(500_000).decode("utf-8", errors="replace")
    except (OSError, ValueError) as error:
        return f"Could not read the page: {error}"
    parser = TextExtractor()
    parser.feed(html)
    return "\n".join(parser.parts)[:1500] or "No text found."

