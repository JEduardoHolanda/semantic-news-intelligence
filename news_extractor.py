from __future__ import annotations as _annotations

from typing import (
    Any as _Any, 
    Dict as _Dict, 
    List as _List, 
    Optional as _Optional, 
    Union as _Union
)

import feedparser

from re import sub as _sub

from newspaper import Article

from curl_cffi import AsyncSession

import urllib.parse

from logging import getLogger as _getLogger

_logger = _getLogger(__name__)

_logger.setLevel("INFO")

def get_default_headers() -> _Dict[str, str]:

    DEFAULT_HEADERS = {
        "user_agent": "JEduardoHolanda/1.0 (https://github.com/JEduardoHolanda)",
        "accept_language": "en-US,en;q=0.9",
        "accept_encoding": "gzip, deflate",
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "connection": "keep-alive",
        "cache_control": "no-cache"
    }

    return DEFAULT_HEADERS

def get_async_session() -> AsyncSession:
    
    headers = get_default_headers()

    session = AsyncSession(
        headers=headers,
        impersonate="chrome120"
    )
    
    return session
    


async def fetch_news(query: str, max_articles: int = 5):
    """
    Searches Google News via RSS and extracts full text from articles.
    """

    encoded_query = urllib.parse.quote(query)
    rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"

    feed = feedparser.parse(rss_url)

    session = get_async_session()

    articles_data = []

    for entry in feed.entries[:max_articles]:

        try:
            resp = await session.get(entry.link)

            if resp.status_code != 200:
                _logger.info(f"❌ Failed to fetch {entry.link}: Status code {resp.status_code}")
                continue

            article = Article(entry.link)
            article.download(input_html=resp.text)
            article.parse()

            if len(article.text) >= 100:
                final_content = article.text
                _logger.info(f"✅ Successfully extracted article text for {entry.link}")
            else:
                final_content = _sub(r'<[^>]+>', ' ', entry.summary).strip()
                _logger.info(f"⚠️ Article text too short for {entry.link}, using summary instead.")

            articles_data.append({
                "title": entry.title,
                "link": entry.link,
                "published": entry.published,
                "content": final_content
            })

            _logger.info(f"✅ Extracted: {entry.title[:50]}...")
        except Exception as e:
            _logger.info(f"❌ Failed to extract {entry.link}: {e}")
            continue
            
    return articles_data
