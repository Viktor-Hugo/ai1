import argparse
import asyncio
import json
import logging
import os
from urllib.parse import quote_plus

from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP
from playwright.async_api import Error as BrowserError, async_playwright

SERVER = FastMCP("news-lab")
SOURCE = "bing-news"
LIMIT = 5


def search_url(query):
    return f"https://www.bing.com/news/search?q={quote_plus(query)}&setlang=ko&cc=KR"


def result(query, status, titles, *, url="", articles=(), detail=None):
    response = {"query": query, "status": status, "source": SOURCE, "url": url,
                "titles": list(titles), "articles": list(articles)}
    if detail:
        response["detail"] = detail
    return response


def parse_results(html, query, url=""):
    """Read headline cards from a Bing News result page."""
    soup = BeautifulSoup(html, "html.parser")
    articles = []
    for card in soup.select("div.news-card[data-title]"):
        title = " ".join(card["data-title"].split())
        if title:
            articles.append({"title": title, "press": card.get("data-author", ""),
                             "link": card.get("data-url", "")})
    if articles:
        articles = articles[:LIMIT]
        return result(query, "ok", [a["title"] for a in articles], url=url, articles=articles)
    if soup.select_one(".no-result-message"):
        return result(query, "empty", [], url=url)
    return result(query, "error", [], url=url, detail="검색 결과 화면을 해석하지 못했습니다.")


@SERVER.tool()
async def search_news_titles(query: str) -> dict:
    """Open Chrome, search Bing News for the query and return the latest headline titles."""
    query = query.strip()
    if not query:
        return result(query, "error", [], detail="검색어를 입력하세요.")
    url = search_url(query)
    try:
        async with async_playwright() as playwright:
            channel = os.environ.get("AI1_CHROMIUM_CHANNEL", "chrome")
            headless = os.environ.get("AI1_HEADLESS") == "1"
            browser = await playwright.chromium.launch(channel=channel, headless=headless)
            try:
                page = await browser.new_page(locale="ko-KR")
                response = await page.goto(url, wait_until="domcontentloaded", timeout=20000)
                if response is None or response.status != 200:
                    code = response.status if response else "없음"
                    return result(query, "error", [], url=url, detail=f"검색 페이지 응답 코드: {code}")
                await page.wait_for_selector("div.news-card, .no-result-message", timeout=10000)
                return parse_results(await page.content(), query, url)
            finally:
                await browser.close()
    except BrowserError as error:
        logging.getLogger("news-lab").warning("%s", error)
        return result(query, "error", [], url=url, detail="Chrome으로 뉴스 검색 페이지를 열 수 없습니다.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", help="터미널 확인용 검색어. 생략하면 MCP 서버로 실행됩니다.")
    args = parser.parse_args()
    if args.query is None:
        SERVER.run(transport="stdio")
    else:
        print(json.dumps(asyncio.run(search_news_titles(args.query)), ensure_ascii=False, indent=2))
