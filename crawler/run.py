# run.py
import argparse, asyncio
from crawler import crawl
from config import (
    START_URL, INITIAL_DELAY_SEC,
    DEFAULT_OUT, DEFAULT_HEADLESS, DEFAULT_CONCURRENCY,
    DEFAULT_BLOCK_RESOURCES,
    DEFAULT_BUFFER_ROWS, DEFAULT_RETRIES, MAX_PAGES
)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", type=str, default=START_URL, help="시작 URL")
    p.add_argument("--out", type=str, default=DEFAULT_OUT, help="출력 CSV 파일 경로")
    p.add_argument("--headless", type=int, default=DEFAULT_HEADLESS, help="0: 브라우저 표시, 1: 헤드리스")
    p.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY, help="동시 브라우저 페이지 수")
    p.add_argument("--block-resources", action="store_false", default=DEFAULT_BLOCK_RESOURCES,
                   help="이미지/폰트 등 리소스를 차단합니다. (기본값: True)")
    p.add_argument("--buffer-rows", type=int, default=DEFAULT_BUFFER_ROWS, help="CSV 버퍼 플러시 단위(행 수)")
    p.add_argument("--retries", type=int, default=DEFAULT_RETRIES, help="상세 페이지 즉시 재시도 횟수")

    a = p.parse_args()

    asyncio.run(crawl(
        start_url=a.url,
        out_csv=a.out,
        headless=bool(a.headless),
        start_delay_ms=INITIAL_DELAY_SEC * 1000,  # ← 항상 60초
        concurrency=a.concurrency,
        block_resources=a.block_resources,
        buffer_rows=a.buffer_rows,
        retries=a.retries,
        max_pages=MAX_PAGES,
    ))

if __name__ == "__main__":
    main()
