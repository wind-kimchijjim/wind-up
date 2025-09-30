import re
from vivino_selectors import (
    YEAR_RE, HEADLINE_CANDIDATES,
    SEL_DETAIL_NAME,
    SEL_TASTE_TABLE, SEL_TASTE_ROWS, SEL_TASTE_LABEL, SEL_TASTE_INDICATOR,
    SEL_PAIRING_CONTAINER, SEL_SMELL_MENTIONS, SEL_SMELL_FLAVOR_GROUP,
    X_FACT_ROW,
)

SAFE_TIMEOUT_MS = 1800

async def safe_text(locator, default: str = "") -> str:
    try:
        await locator.first.wait_for(state="attached", timeout=SAFE_TIMEOUT_MS)
        t = await locator.first.inner_text()
        return " ".join(t.split())
    except Exception:
        return default

async def safe_attr(locator, name: str, default: str = "") -> str:
    try:
        await locator.first.wait_for(state="attached", timeout=SAFE_TIMEOUT_MS)
        v = await locator.first.get_attribute(name)
        return v if v is not None else default
    except Exception:
        return default

def percent_from_style(style: str) -> int:
    if not style:
        return 0
    m = re.search(r"left:\s*([\d.]+)%", style)
    return int(round(float(m.group(1)))) if m else 0

async def get_fact_value(page, label: str) -> str:
    try:
        loc = page.locator(X_FACT_ROW.format(label=label))
        await loc.first.wait_for(timeout=1200)
        text = await loc.first.inner_text()
        return " ".join(text.split())
    except Exception:
        return ""

async def _parse_name_and_vintage(page) -> tuple[str, str]:
    headline_text = ""
    for sel in HEADLINE_CANDIDATES:
        headline_text = await safe_text(page.locator(sel))
        if headline_text:
            break
    if not headline_text:
        headline_text = await safe_attr(page.locator("meta[property='og:title']"), "content", "")
    m = YEAR_RE.search(headline_text or "")
    vintage = m.group(1) if m else ""
    name = await safe_text(page.locator(SEL_DETAIL_NAME))
    if not name:
        name = re.sub(r"\b\d{4}\b", "", headline_text or "").strip()
    return name, vintage

async def _description_from_facts(page) -> str:
    try:
        rows = page.locator('table[class*="wineFacts__wineFacts"] tr[data-testid="wineFactRow"]')
        n = await rows.count()
    except Exception:
        n = 0
    for i in range(n):
        row = rows.nth(i)
        try:
            headers = await row.locator('[class*="wineFacts__headerLabel"]').all_text_contents()
            header_text = " ".join(t.strip().lower() for t in headers)
            if "wine description" in header_text:
                return await safe_text(row.locator('td[class*="wineFacts__fact"]'))
        except Exception:
            continue
    return ""

async def parse_description(page) -> str:
    desc = await _description_from_facts(page)
    if desc:
        return desc
    for sel, attr in [("meta[name='description']", "content"), ("meta[property='og:description']", "content")]:
        txt = await safe_attr(page.locator(sel), attr, "")
        if txt:
            return txt.strip()
    for sel in [
        "[data-cy='wine-description']", "[data-cy='wine-notes']",
        ".wineDescription", ".wineNotes", ".wineryNotes"
    ]:
        txt = await safe_text(page.locator(sel))
        if txt:
            return txt
    return ""

async def parse_taste(page) -> str:
    try:
        await page.locator(SEL_TASTE_TABLE).first.wait_for(timeout=1200)
    except Exception:
        return ""
    rows = page.locator(SEL_TASTE_ROWS)
    try:
        n = await rows.count()
    except Exception:
        n = 0
    parts = []
    for i in range(n):
        row = rows.nth(i)
        labels = row.locator(SEL_TASTE_LABEL)
        try:
            if await labels.count() < 2:
                continue
            left_label = await safe_text(labels.nth(0))
            right_label = await safe_text(labels.nth(1))
            style = await safe_attr(row.locator(SEL_TASTE_INDICATOR), "style")
            pct = percent_from_style(style)
            side = right_label if pct >= 50 else left_label
            parts.append(f"{left_label}–{right_label}: {side}({pct}%)")
        except Exception:
            continue
    return "; ".join([p for p in parts if p])

async def parse_smell(page) -> str:
    nodes = page.locator(SEL_SMELL_MENTIONS)
    try:
        cnt = await nodes.count()
    except Exception:
        cnt = 0
    items = []
    for i in range(cnt):
        mnode = nodes.nth(i)
        mentions_text = await safe_text(mnode)
        group = await safe_text(mnode.locator(SEL_SMELL_FLAVOR_GROUP))
        num = ""
        mm = re.search(r"(\d+)", mentions_text or "")
        if mm:
            num = mm.group(1)
        if group and num:
            items.append(f"{group}({num})")
    return "; ".join(items)

async def parse_pairing(page) -> str:
    anchors = page.locator(SEL_PAIRING_CONTAINER)
    try:
        cnt = await anchors.count()
    except Exception:
        cnt = 0
    xs = []
    for i in range(cnt):
        a = anchors.nth(i)
        label = await safe_text(a.locator("div").last) or await safe_attr(a.locator("[role='img']"), "aria-label", "")
        if label:
            xs.append(label)
    return "; ".join(xs)

async def parse_detail(page, detail_url: str) -> dict:
    await page.goto(detail_url, wait_until="domcontentloaded", timeout=25_000)
    name, vintage = await _parse_name_and_vintage(page)
    grapes = await get_fact_value(page, "Grapes")
    abv = await get_fact_value(page, "Alcohol content")
    description = await parse_description(page)
    taste = await parse_taste(page)
    smell = await parse_smell(page)
    pairing = await parse_pairing(page)
    return {
        "type": "Sparkling",
        "detail_url": detail_url,
        "name": name,
        "vintage": vintage,
        "country": "",
        "region": "",
        "winery": "",
        "price": "",
        "img_url": "",
        "rating": "",
        "rating_count": "",
        "grapes": grapes,
        "abv": abv,
        "description": description,
        "taste": taste,
        "smell": smell,
        "pairing": pairing,
    }
