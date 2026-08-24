from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pymupdf


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pdf-render",
        description="Render one complete PDF page to PNG without cropping or enhancement.",
    )
    parser.add_argument("pdf", type=Path, help="Input PDF path")
    parser.add_argument("page", type=int, help="One-based page number")
    parser.add_argument("dpi", type=int, nargs="?", default=300, help="Render DPI (default: 300)")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Output directory (default: _pdf-rendered beside the input PDF)",
    )
    return parser.parse_args()


def safe_output_path(output_dir: Path, pdf_path: Path, page: int, dpi: int) -> Path:
    base = output_dir / f"{pdf_path.stem}-page-{page:02d}-{dpi}dpi.png"
    if not base.exists():
        return base
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return output_dir / (
        f"{pdf_path.stem}-page-{page:02d}-{dpi}dpi-{stamp}-{uuid4().hex[:8]}.png"
    )


def main() -> int:
    args = parse_args()
    pdf_path = args.pdf.expanduser().resolve(strict=True)
    if not pdf_path.is_file():
        raise ValueError(f"Not a file: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF: {pdf_path}")
    if args.page < 1:
        raise ValueError("Page number must be at least 1")
    if not 36 <= args.dpi <= 1200:
        raise ValueError("DPI must be between 36 and 1200")

    output_dir = (
        args.output_dir.expanduser().resolve()
        if args.output_dir is not None
        else pdf_path.parent / "_pdf-rendered"
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = safe_output_path(output_dir, pdf_path, args.page, args.dpi)

    with pymupdf.open(pdf_path) as document:
        if args.page > document.page_count:
            raise ValueError(f"Page {args.page} exceeds PDF page count {document.page_count}")
        page = document[args.page - 1]
        page_rect = page.rect
        pixmap = page.get_pixmap(dpi=args.dpi, alpha=False, annots=True)
        pixmap.save(output_path)
        rendered_width = pixmap.width
        rendered_height = pixmap.height
        page_count = document.page_count

    reopened = pymupdf.Pixmap(output_path)
    if reopened.width != rendered_width or reopened.height != rendered_height:
        raise RuntimeError("PNG reopen verification returned different dimensions")

    result = {
        "engine": f"PyMuPDF {pymupdf.__version__} / MuPDF {pymupdf.mupdf_version}",
        "pdf": str(pdf_path),
        "page": args.page,
        "pageCount": page_count,
        "dpi": args.dpi,
        "pagePoints": [round(page_rect.width, 3), round(page_rect.height, 3)],
        "output": str(output_path),
        "width": reopened.width,
        "height": reopened.height,
        "bytes": output_path.stat().st_size,
        "reopen": True,
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"pdf-render: {error}", file=sys.stderr)
        raise SystemExit(1)
