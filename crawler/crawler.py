import os
import csv
import random
import asyncio
from typing import Optional, List, Dict, Any

from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from vivino_selectors import SEL_CARD_LINKS
from detail_parser import parse_detail
from list_scraper import (
    scroll_to_load_all_cards,
    extract_listing_batch,
    goto_next_page,
)

HEADERS = [
    "type", "detail_url", "name", "vintage",
    "country", "region", "winery", "price",
    "img_url", "rating", "rating_count",
    "grapes", "abv", "description",
    "taste", "smell", "pairing"
]

async def _open_chrome_browser(p, *, headless: bool, chrome_executable: Optional[str]):
    launch_args = ["--disable-blink-features=AutomationControlled", "--lang=en-US"]
    browser = None
    try:
        browser = await p.chromium.launch(channel="chrome", headless=headless, args=launch_args)
    except Exception:
        pass
    if browser is None and chrome_executable:
        try:
            browser = await p.chromium.launch(executable_path=chrome_executable, headless=headless, args=launch_args)
        except Exception:
            pass
    if browser is None:
        browser = await p.chromium.launch(headless=headless, args=launch_args)
    context = await browser.new_context(viewport={"width": 1400, "height": 1000}, locale="en-US")
    page = await context.new_page()
    return browser, context, page

async def _enable_speed_routes(context, enable: bool):
    if not enable:
        return
    async def handler(route):
        rtype = route.request.resource_type
        if rtype in {"image", "media", "font"}:
            await route.abort()
        else:
            await route.continue_()
    await context.route("**/*", handler)

async def _gather_details(context, detail_urls: List[str], concurrency: int, retries: int) -> List[Dict[str, Any]]:
    n = max(1, concurrency)
    pages = [await context.new_page() for _ in range(n)]
    page_q: asyncio.Queue = asyncio.Queue()
    for p in pages:
        await page_q.put(p)

    results: List[Dict[str, Any]] = [{h: "" for h in HEADERS} for _ in range(len(detail_urls))]

    async def worker(idx: int, url: str):
        page = await page_q.get()
        try:
            attempt = 0
            while True:
                try:
                    results[idx] = await parse_detail(page, url)
                    break
                except PlaywrightTimeoutError:
                    attempt += 1
                    if attempt > retries:
                        results[idx] = {h: "" for h in HEADERS}
                        results[idx]["detail_url"] = url
                        break
                    try:
                        await page.goto("about:blank", timeout=5_000)
                    except Exception:
                        pass
                    await page.wait_for_timeout(random.randint(200, 600))
                except Exception:
                    attempt += 1
                    if attempt > retries:
                        results[idx] = {h: "" for h in HEADERS}
                        results[idx]["detail_url"] = url
                        break
                    try:
                        await page.goto("about:blank", timeout=5_000)
                    except Exception:
                        pass
                    await page.wait_for_timeout(random.randint(200, 600))
        finally:
            await page_q.put(page)

    await asyncio.gather(*[worker(i, u) for i, u in enumerate(detail_urls)])

    try:
        while not page_q.empty():
            p = await page_q.get()
            try:
                await p.close()
            except Exception:
                pass
    except Exception:
        pass
    return results

async def crawl(start_url: str,
                out_csv: str = "output/vivino_listings.csv",
                headless: bool = False,
                start_delay_ms: int = 60_000,
                chrome_executable: Optional[str] = None,
                concurrency: int = 24,
                block_resources: bool = True,
                buffer_rows: int = 300,
                retries: int = 1,
                max_pages: int = 85):

    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    new_file = not os.path.exists(out_csv)
    f = open(out_csv, "a", newline="", encoding="utf-8")
    writer = csv.writer(f)
    if new_file:
        writer.writerow(HEADERS)

    buffer: List[List[str]] = []

    async def _flush_buffer_async():
        nonlocal buffer
        if not buffer:
            return
        rows = buffer
        buffer = []
        await asyncio.to_thread(writer.writerows, rows)

    async with async_playwright() as p:
        browser = context = page = None
        try:
            browser, context, page = await _open_chrome_browser(
                p, headless=headless, chrome_executable=chrome_executable
            )
            await _enable_speed_routes(context, enable=block_resources)

            await page.goto(start_url, wait_until="domcontentloaded", timeout=45_000)

            if start_delay_ms > 0:
                print(f"시작 전 {start_delay_ms//1000}초 대기")
                await page.wait_for_timeout(start_delay_ms)

            page_idx = 1
            while True:
                await page.locator(SEL_CARD_LINKS).first.wait_for(timeout=30_000)
                await scroll_to_load_all_cards(page)

                hrefs, card_info_map = await extract_listing_batch(page)
                print(f"[페이지 {page_idx}] 카드 수: {len(hrefs)}")
                if not hrefs:
                    break

                page_conc = max(1, min(concurrency, len(hrefs)))
                details = await _gather_details(context, hrefs, concurrency=page_conc, retries=retries)

                for url, d in zip(hrefs, details):
                    card = card_info_map.get(url, {})
                    merged = dict(d)
                    for k in ("img_url", "winery", "country", "region", "rating", "rating_count", "price"):
                        if not merged.get(k) and card.get(k):
                            merged[k] = card[k]
                    if not merged.get("detail_url"):
                        merged["detail_url"] = url
                    buffer.append([merged.get(h, "") for h in HEADERS])
                    if len(buffer) >= buffer_rows:
                        await _flush_buffer_async()

                moved = await goto_next_page(page)
                if not moved:
                    print("다음 페이지 없음. 종료.")
                    break
                page_idx += 1
                if page_idx > max_pages:
                    print(f"{max_pages}페이지까지만 수집 후 종료.")
                    break

        finally:
            try:
                await _flush_buffer_async()
            except Exception:
                pass
            if context:
                try: await context.close()
                except Exception: pass
            if browser:
                try: await browser.close()
                except Exception: pass
            f.close()
            print(f"완료: {out_csv}")
