import re
from urllib.parse import urljoin

from vivino_selectors import (
    SEL_CARD_LINKS, SEL_NEXT,
    CARD_CONTAINER_BY_ANCHOR, CARD_IMG_BG, CARD_IMG_FALLBACK,
    CARD_WINERY, CARD_REGION_COUNTRY,
    CARD_RATING, CARD_RATING_COUNT,
    CARD_PRICE, CARD_PRICE_STRIKE,
)

SAFE_MS = 1500
BG_URL_RE = re.compile(r'url\(["\']?(?P<u>[^)"\']+)["\']?\)')
INT_RE = re.compile(r"(\d+)")

async def _safe_text(locator, default: str = "") -> str:
    try:
        await locator.first.wait_for(state="attached", timeout=SAFE_MS)
        t = await locator.first.inner_text()
        return " ".join(t.split())
    except Exception:
        return default

async def _safe_attr(locator, name: str, default: str = "") -> str:
    try:
        await locator.first.wait_for(state="attached", timeout=SAFE_MS)
        v = await locator.first.get_attribute(name)
        return v if v is not None else default
    except Exception:
        return default

def _normalize_url(u: str) -> str:
    if not u:
        return ""
    return ("https:" + u) if u.startswith("//") else u

def _bg_to_url(style: str) -> str:
    if not style:
        return ""
    m = BG_URL_RE.search(style)
    return m.group("u") if m else ""

async def scroll_to_load_all_cards(page, max_rounds: int = 14, stable_rounds: int = 2):
    import random
    prev = -1
    stable = 0
    for _ in range(max_rounds):
        try:
            await page.mouse.wheel(0, random.randint(900, 1600))
            await page.wait_for_timeout(random.randint(110, 240))
        except Exception:
            pass
        try:
            curr = await page.locator(SEL_CARD_LINKS).count()
        except Exception:
            curr = 0
        if curr <= prev:
            stable += 1
        else:
            stable = 0
        prev = curr
        if stable >= stable_rounds:
            break
    try:
        await page.mouse.wheel(0, 600)
        await page.mouse.wheel(0, -600)
    except Exception:
        pass

async def extract_listing_batch(page):
    links = page.locator(SEL_CARD_LINKS)
    try:
        n = await links.count()
    except Exception:
        n = 0

    hrefs = await links.evaluate_all(
        "els => els.map(a => a.getAttribute('href')).filter(Boolean)"
    ) if n else []
    hrefs = [urljoin('https://www.vivino.com', h) for h in hrefs]
    hrefs = list(dict.fromkeys(hrefs))

    info = {}
    for i in range(n):
        a = links.nth(i)
        href = await _safe_attr(a, "href", "")
        if not href:
            continue
        url = urljoin("https://www.vivino.com", href)
        card = a.locator(CARD_CONTAINER_BY_ANCHOR)

        bg_style = await _safe_attr(card.locator(CARD_IMG_BG), "style", "")
        img_url = _bg_to_url(bg_style) or await _safe_attr(card.locator(CARD_IMG_FALLBACK), "src", "")
        img_url = _normalize_url(img_url)

        winery = await _safe_text(card.locator(CARD_WINERY))
        region_label = await _safe_text(card.locator(CARD_REGION_COUNTRY))
        rating = await _safe_text(card.locator(CARD_RATING))
        rating_cnt_raw = await _safe_text(card.locator(CARD_RATING_COUNT))
        m = INT_RE.search(rating_cnt_raw or "")
        rating_cnt = m.group(1) if m else ""

        price = await _safe_text(card.locator(CARD_PRICE)) or await _safe_text(card.locator(CARD_PRICE_STRIKE))

        country = ""
        region = ""
        if region_label:
            parts = [p.strip() for p in region_label.split(",") if p.strip()]
            if len(parts) >= 2:
                country = parts[-1]
                region = ", ".join(parts[:-1])
            else:
                region = region_label

        info[url] = {
            "detail_url": url,
            "img_url": img_url,
            "winery": winery,
            "country": country,
            "region": region,
            "rating": rating,
            "rating_count": rating_cnt,
            "price": price,
        }
    return hrefs, info

async def goto_next_page(page) -> bool:
    next_btn = page.locator(SEL_NEXT)
    if await next_btn.count() == 0:
        return False

    before_url = page.url
    first_before = page.locator(SEL_CARD_LINKS).first

    await next_btn.scroll_into_view_if_needed()
    await page.wait_for_timeout(120)
    await next_btn.click(timeout=15_000)

    try:
        await page.wait_for_load_state("domcontentloaded", timeout=8_000)
    except Exception:
        pass
    try:
        await first_before.wait_for(state="detached", timeout=8_000)
    except Exception:
        if page.url == before_url:
            await page.locator(SEL_CARD_LINKS).first.wait_for(timeout=12_000)
    return True
