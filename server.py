
import logging
import re
from typing import Any

import feedparser
import requests
from bs4 import BeautifulSoup
from mcp.server import MCPServer


# --------------------------------------------------
# Configuration
# --------------------------------------------------

MEDIUM_RSS_URL = "https://medium.com/feed/@minaxijoshi3101"

MAX_ARTICLES = 100
MAX_ARTICLE_CHARS = 10000

HEADERS = {
    "User-Agent": "Mozilla/5.0 MediumMCPAssistant/1.0"
}

logger = logging.getLogger("medium-mcp-server")

# Create the MCP server
mcp = MCPServer("Medium Personal Knowledge Server")


# --------------------------------------------------
# Helper function 1: Clean HTML content
# --------------------------------------------------

def clean_html(html_content: str) -> str:
    """Convert HTML content into readable plain text."""

    if not html_content:
        return ""

    soup = BeautifulSoup(html_content, "html.parser")

    # Remove unnecessary elements
    for element in soup(["script", "style", "noscript"]):
        element.decompose()

    return soup.get_text(separator=" ", strip=True)


# --------------------------------------------------
# Helper function 2: Fetch Medium RSS feed
# --------------------------------------------------

def fetch_articles() -> list[dict[str, Any]]:
    """Fetch and parse articles from the Medium RSS feed."""

    try:
        response = requests.get(
            MEDIUM_RSS_URL,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

        if feed.bozo and not feed.entries:
            raise ValueError("Medium returned an invalid RSS feed.")

        articles = []

        for entry in feed.entries[:MAX_ARTICLES]:

            content_html = ""

            if entry.get("content"):
                content_html = entry.content[0].get("value", "")

            if not content_html:
                content_html = entry.get("summary", "")

            article = {
                "title": entry.get("title", "Untitled"),
                "url": entry.get("link", ""),
                "published": entry.get("published", "Unknown"),
                "summary": clean_html(entry.get("summary", "")),
                "content": clean_html(content_html),
            }

            articles.append(article)

        return articles

    except requests.RequestException as exc:
        logger.exception("Unable to fetch Medium RSS feed")
        raise RuntimeError(
            f"Unable to connect to Medium RSS: {exc}"
        ) from exc


# --------------------------------------------------
# Tool 1: List Medium articles
# --------------------------------------------------

@mcp.tool()
def list_articles(limit: int = 10) -> str:
    """
    List the latest articles published on my Medium profile.

    Args:
        limit: Maximum number of articles to return.
    """

    if limit < 1 or limit > 30:
        return "Please provide a limit between 1 and 30."

    articles = fetch_articles()

    if not articles:
        return "No articles were found in the Medium RSS feed."

    results = articles[:limit]

    output = []

    for index, article in enumerate(results, start=1):

        output.append(
            f"{index}. {article['title']}\n"
            f"URL: {article['url']}\n"
            f"Published: {article['published']}"
        )

    return "\n\n".join(output)


# --------------------------------------------------
# Tool 2: Search Medium articles
# --------------------------------------------------

@mcp.tool()
def search_articles(query: str) -> str:
    """
    Search Medium articles using a keyword or phrase.

    Searches article titles, summaries and available RSS content.

    Args:
        query: Keyword or phrase to search for.
    """

    query = query.strip()

    if not query:
        return "Please provide a search keyword."

    if len(query) > 150:
        return "Search query is too long. Use 150 characters or fewer."

    articles = fetch_articles()

    matches = []

    for article in articles:

        searchable_text = " ".join([
            article["title"],
            article["summary"],
            article["content"]
        ]).lower()

        if query.lower() in searchable_text:
            matches.append(article)

    if not matches:
        return (
            f"No matching articles found for '{query}'. "
            "The RSS feed may not contain all historical articles "
            "or their complete content."
        )

    output = []

    for index, article in enumerate(matches, start=1):

        output.append(
            f"Article {index}: {article['title']}\n"
            f"URL: {article['url']}\n"
            f"Published: {article['published']}\n"
            f"Summary: {article['summary'][:500]}\n"
            f"Available content: {article['content'][:1500]}"
        )

    return "\n\n".join(output)


# --------------------------------------------------
# Tool 3: Read an individual Medium article
# --------------------------------------------------

@mcp.tool()
def read_article(url: str) -> str:
    """
    Read the article content available in the Medium RSS feed.

    Args:
        url: URL of an article from my Medium profile.
    """

    url = url.strip()

    # Only allow article URLs from Medium.
    if not re.match(
        r"^https://medium\.com/",
        url,
        flags=re.IGNORECASE
    ):
        return "Only Medium article URLs are supported."

    articles = fetch_articles()

    article = next(
        (item for item in articles if item["url"] == url),
        None
    )

    if not article:
        return (
            "This article was not found in the available Medium RSS feed. "
            "It may be outside the feed's coverage."
        )

    content = article["content"]

    if not content:
        content = article["summary"]

    if not content:
        content = (
            "No readable article content is available in the RSS feed."
        )

    content = content[:MAX_ARTICLE_CHARS]

    return (
        f"Title: {article['title']}\n"
        f"URL: {article['url']}\n"
        f"Published: {article['published']}\n\n"
        f"Available article content:\n{content}\n\n"
        "Note: This is the content available through the RSS feed. "
        "It may be incomplete and is not necessarily the full article."
    )


# --------------------------------------------------
# Start MCP server
# --------------------------------------------------

if __name__ == "__main__":
    mcp.run()
