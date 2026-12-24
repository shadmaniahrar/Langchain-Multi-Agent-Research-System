from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re


load_dotenv()

tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

# WEB SEARCH TOOL:
@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic."""
    results = tavily.search(query=query, max_results=5)

    out = []
    for r in results.get("results", []):
        out.append(
            f"Title: {r.get('title', '')}\n"
            f"URL: {r.get('url', '')}\n"
            f"Snippet: {r.get('content', '')}\n"
        )

    return "\n----\n".join(out)

# WEB SCRAPING TOOL:
@tool
def scrape_webpage(url: str, max_chars: int = 2000) -> str:
    """Fetch a webpage and extract clean readable text using BeautifulSoup."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        return f"URL: {url}\nError: Failed to fetch page ({exc})"

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"

    lines = [
        line.strip()
        for line in soup.get_text(separator="\n").splitlines()
        if line.strip()
    ]
    text = "\n".join(lines)

    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + "..."

    return f"Title: {title}\nURL: {url}\nContent:\n{text}"