#!/usr/bin/env python3
"""Crawl LIKMS bill search results and export them to Excel."""

from __future__ import annotations

import argparse
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup, NavigableString, Tag
from openpyxl import Workbook


BASE_URL = "https://likms.assembly.go.kr"
SEARCH_PAGE = "/bill/bi/bill/sch/detailedSchPage.do"
SEARCH_API = "/bill/bi/bill/sch/findSchPaging.do"
SUMMARY_POPUP = "/bill/bi/popup/billSummary.do"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
)


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


class LikmsCrawler:
    def __init__(self, delay: float = 0.3, timeout: int = 30) -> None:
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": USER_AGENT,
                "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
            }
        )
        self.csrf_token = ""
        self.referer = urljoin(BASE_URL, SEARCH_PAGE)
        self.form_defaults: dict[str, str] = {}

    def initialize(self) -> None:
        response = self.session.get(self.referer, timeout=self.timeout)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        csrf = soup.select_one('meta[name="_csrf"]')
        form = soup.select_one("form#form")
        if csrf is None or not csrf.get("content"):
            raise RuntimeError("CSRF 토큰을 찾을 수 없습니다.")
        if form is None:
            raise RuntimeError("검색 폼을 찾을 수 없습니다.")

        self.csrf_token = csrf["content"]
        self.form_defaults = self._extract_form_defaults(form)

    def _extract_form_defaults(self, form: Tag) -> dict[str, str]:
        data: dict[str, str] = {}
        for element in form.select("input[name], select[name], textarea[name]"):
            name = element.get("name")
            if not name:
                continue

            if element.name == "select":
                selected = element.select_one("option[selected]") or element.select_one("option")
                value = selected.get("value", "") if selected else ""
            elif element.get("type") in {"checkbox", "radio"} and not element.has_attr("checked"):
                continue
            else:
                value = element.get("value", "")
            data[name] = value
        return data

    def search_page(self, page: int, rows: int, filters: dict[str, str]) -> tuple[list[dict[str, Any]], int | None]:
        params = dict(self.form_defaults)
        params.update(filters)
        params.update({"detailedTab": "billDtl", "page": str(page), "rows": str(rows)})

        response = self.session.post(
            urljoin(BASE_URL, SEARCH_API),
            data=params,
            headers={
                "X-CSRF-TOKEN": self.csrf_token,
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.referer,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        total_count = self._extract_total_count(soup)
        return self._parse_rows(soup), total_count

    def _extract_total_count(self, soup: BeautifulSoup) -> int | None:
        count = soup.select_one("#pager_count_text")
        if count is None:
            return None
        digits = re.sub(r"[^0-9]", "", count.get("value", ""))
        return int(digits) if digits else None

    def _parse_rows(self, soup: BeautifulSoup) -> list[dict[str, Any]]:
        headers = [clean_text(th.get_text(" ", strip=True)) for th in soup.select("table th")]
        rows: list[dict[str, Any]] = []

        for tr in soup.select("tbody tr"):
            cells = tr.select("td")
            if not cells:
                continue

            row: dict[str, Any] = {}
            detail_link = tr.select_one('a[onclick*="goDetailPage"]')
            summary_link = tr.select_one('a[onclick*="openSummaryPopup"]')

            for index, cell in enumerate(cells):
                header = headers[index] if index < len(headers) else f"column_{index + 1}"
                row[header] = self._cell_text(header, cell)

            if isinstance(detail_link, Tag):
                row["bill_id"] = detail_link.get("data-bill-id", "")
                row["detail_url"] = urljoin(
                    BASE_URL,
                    f"/bill/bi/billDetailPage.do?billId={detail_link.get('data-bill-id', '')}",
                )
                status = detail_link.select_one("i")
                if status:
                    row["의안상태"] = clean_text(status.get_text(" ", strip=True))

            if isinstance(summary_link, Tag):
                row["summary_url"] = urljoin(
                    BASE_URL,
                    f"{SUMMARY_POPUP}?billId={summary_link.get('data-bill-id', '')}",
                )
            rows.append(row)
        return rows

    def _cell_text(self, header: str, cell: Tag) -> str:
        if header == "의안명":
            link = cell.select_one('a[onclick*="goDetailPage"]')
            if isinstance(link, Tag):
                direct_text = " ".join(
                    str(child).strip() for child in link.children if isinstance(child, NavigableString)
                )
                return clean_text(direct_text) or clean_text(link.get_text(" ", strip=True))
        return clean_text(cell.get("title") or cell.get_text(" ", strip=True))

    def fetch_summary(self, bill_id: str) -> str:
        if not bill_id:
            return ""

        response = self.session.get(
            urljoin(BASE_URL, f"{SUMMARY_POPUP}?billId={bill_id}"),
            headers={"Referer": self.referer},
            timeout=self.timeout,
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        content = soup.select_one(".pop_cont") or soup.body
        if content is None:
            return ""

        for removable in content.select("script, style, button, a.pop_x, .pop_btn, .btn_close"):
            removable.decompose()
        text = clean_text(content.get_text(" ", strip=True))
        return text.replace("의안 상세정보 인쇄 창닫기", "").strip()


def export_excel(rows: list[dict[str, Any]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "bills"

    preferred = [
        "의안번호",
        "의안명",
        "의안상태",
        "제안자구분",
        "제안일자",
        "의결일자",
        "의결결과",
        "심사진행상태",
        "제안이유 및 주요내용(팝업)",
        "bill_id",
        "detail_url",
        "summary_url",
    ]
    extra = sorted({key for row in rows for key in row.keys()} - set(preferred))
    headers = [key for key in preferred if any(key in row for row in rows)] + extra

    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(header, "") for header in headers])

    for column_cells in sheet.columns:
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        sheet.column_dimensions[column_cells[0].column_letter].width = min(max(max_length + 2, 10), 80)

    workbook.save(output)


def build_filters(args: argparse.Namespace) -> dict[str, str]:
    filters = {
        "billNm": args.bill_name or "",
        "billNo": args.bill_no or "",
        "represent": args.representative or "",
        "fromPropDt": args.from_prop_date or "",
        "toPropDt": args.to_prop_date or "",
    }
    return {key: value for key, value in filters.items() if value}


def crawl_bills(
    *,
    output: Path,
    pages: int = 1,
    rows: int = 10,
    filters: dict[str, str] | None = None,
    max_records: int = 0,
    delay: float = 0.3,
    include_summary: bool = True,
) -> dict[str, Any]:
    crawler = LikmsCrawler(delay=delay)
    crawler.initialize()

    collected_rows: list[dict[str, Any]] = []
    total_count: int | None = None
    filters = filters or {}

    for page in range(1, pages + 1):
        page_rows, total_count = crawler.search_page(page=page, rows=rows, filters=filters)
        if not page_rows:
            break

        for row in page_rows:
            if include_summary:
                row["제안이유 및 주요내용(팝업)"] = crawler.fetch_summary(str(row.get("bill_id", "")))
                time.sleep(delay)
            collected_rows.append(row)
            if max_records and len(collected_rows) >= max_records:
                break

        if max_records and len(collected_rows) >= max_records:
            break
        time.sleep(delay)

    export_excel(collected_rows, output)
    return {
        "output": output,
        "rows": collected_rows,
        "record_count": len(collected_rows),
        "total_count": total_count,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="의안정보시스템 검색 결과와 주요내용 팝업을 Excel로 저장합니다.")
    parser.add_argument("--output", default="output/likms_bills.xlsx", help="저장할 Excel 파일 경로")
    parser.add_argument("--pages", type=int, default=1, help="수집할 검색 결과 페이지 수")
    parser.add_argument("--rows", type=int, default=10, choices=[10, 20, 30, 50, 100], help="페이지당 결과 수")
    parser.add_argument("--max-records", type=int, default=0, help="최대 수집 건수. 0이면 pages 기준으로 수집")
    parser.add_argument("--delay", type=float, default=0.3, help="요청 사이 대기 시간(초)")
    parser.add_argument("--no-summary", action="store_true", help="팝업 주요내용 수집을 생략")
    parser.add_argument("--bill-name", help="의안명 검색어")
    parser.add_argument("--bill-no", help="의안번호")
    parser.add_argument("--representative", help="대표발의자/제안자")
    parser.add_argument("--from-prop-date", help="제안일자 시작일: YYYY-MM-DD")
    parser.add_argument("--to-prop-date", help="제안일자 종료일: YYYY-MM-DD")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = crawl_bills(
        output=Path(args.output),
        pages=args.pages,
        rows=args.rows,
        filters=build_filters(args),
        max_records=args.max_records,
        delay=args.delay,
        include_summary=not args.no_summary,
    )
    total_count = result["total_count"]
    total_message = f" / 전체 {total_count:,}건" if total_count is not None else ""
    print(f"Excel 저장 완료: {args.output} ({result['record_count']:,}건{total_message})")


if __name__ == "__main__":
    main()
