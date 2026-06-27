from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import Flask, render_template, request, send_from_directory

from likms_crawler import crawl_bills


ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "output"

app = Flask(__name__)


def _positive_int(value: str, default: int, minimum: int, maximum: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(number, maximum))


def _build_filters(form: dict[str, str]) -> dict[str, str]:
    keyword = form.get("keyword", "").strip()
    search_field = form.get("search_field", "billNm")
    filters: dict[str, str] = {}

    if keyword and search_field in {"billNm", "represent", "billNo"}:
        filters[search_field] = keyword

    for source, target in {
        "from_prop_date": "fromPropDt",
        "to_prop_date": "toPropDt",
    }.items():
        value = form.get(source, "").strip()
        if value:
            filters[target] = value
    return filters


@app.get("/")
def index():
    return render_template("index.html", form={}, result=None, error=None)


@app.post("/crawl")
def crawl():
    form = request.form.to_dict()
    pages = _positive_int(form.get("pages", ""), default=5, minimum=1, maximum=30)
    rows = _positive_int(form.get("rows", ""), default=10, minimum=10, maximum=100)
    if rows not in {10, 20, 30, 50, 100}:
        rows = 10

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"likms_{timestamp}_{uuid4().hex[:8]}.xlsx"
    output = OUTPUT_DIR / filename

    try:
        result = crawl_bills(
            output=output,
            pages=pages,
            rows=rows,
            filters=_build_filters(form),
            delay=0.2,
            include_summary=form.get("include_summary") == "on",
        )
    except Exception as exc:
        return render_template("index.html", form=form, result=None, error=str(exc)), 500

    preview = result["rows"][:10]
    page_result = {
        "filename": filename,
        "record_count": result["record_count"],
        "total_count": result["total_count"],
        "preview": preview,
    }
    return render_template("index.html", form=form, result=page_result, error=None)


@app.get("/download/<path:filename>")
def download(filename: str):
    return send_from_directory(OUTPUT_DIR, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
