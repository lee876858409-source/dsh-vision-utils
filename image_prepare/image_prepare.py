#!/usr/bin/env python3
"""Prepare explicitly selected images for safe DSH attachment input.

The tool never overwrites or deletes source files. Processed copies are written
to a sibling ``_dsh-ready`` directory and are verified before being reported as
READY.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import math
import os
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageOps, UnidentifiedImageError


SUPPORTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
FORMAT_SUFFIX = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}
DEFAULT_MAX_EDGE = 1800
DEFAULT_MAX_BYTES = 3_400_000
MIN_EDGE = 320
JPEG_QUALITIES = (95, 93, 90, 88, 85, 82, 80, 76, 72, 68)
WEBP_QUALITIES = (95, 92, 90, 88, 85, 82, 78, 74, 70)
ORIENTATION_TAG = 274


@dataclass(frozen=True)
class Inspection:
    path: Path
    image_format: str
    width: int
    height: int
    bytes: int
    sha256: str
    has_alpha: bool

    @property
    def longest_edge(self) -> int:
        return max(self.width, self.height)


@dataclass(frozen=True)
class OutputCheck:
    width: int
    height: int
    bytes: int
    image_format: str
    ratio_ok: bool
    edge_ok: bool
    bytes_ok: bool
    psnr_db: float | None

    @property
    def ready(self) -> bool:
        return self.ratio_ok and self.edge_ok and self.bytes_ok


@dataclass(frozen=True)
class ProcessResult:
    source: Path
    original: Inspection | None
    action: str
    output: Path | None
    check: OutputCheck | None
    ready: bool
    reason: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def format_bytes(value: int) -> str:
    return f"{value / (1024 * 1024):.2f} MB ({value} bytes)"


def has_alpha(image: Image.Image) -> bool:
    return image.mode in {"RGBA", "LA"} or (
        image.mode == "P" and "transparency" in image.info
    )


def inspect_image(path: Path) -> Inspection:
    if not path.is_file():
        raise ValueError("不是可读取的文件")
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError("仅支持 JPG / JPEG / PNG / WebP")

    try:
        with Image.open(path) as probe:
            detected_format = (probe.format or "").upper()
            probe.verify()
        if detected_format not in FORMAT_SUFFIX:
            raise ValueError(f"不支持的实际图片格式：{detected_format or 'UNKNOWN'}")
        with Image.open(path) as image:
            image.load()
            oriented = ImageOps.exif_transpose(image)
            width, height = oriented.size
            alpha = has_alpha(oriented)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError(f"图片损坏或无法完整解码：{exc}") from exc

    expected = "JPEG" if path.suffix.lower() in {".jpg", ".jpeg"} else path.suffix[1:].upper()
    if expected == "JPG":
        expected = "JPEG"
    if detected_format != expected:
        raise ValueError(
            f"扩展名声明为 {expected}，实际内容为 {detected_format}；仅报告，不自动修复"
        )

    stat = path.stat()
    return Inspection(
        path=path,
        image_format=detected_format,
        width=width,
        height=height,
        bytes=stat.st_size,
        sha256=sha256_file(path),
        has_alpha=alpha,
    )


def scaled_size(width: int, height: int, max_edge: int) -> tuple[int, int]:
    longest = max(width, height)
    if longest <= max_edge:
        return width, height
    scale = max_edge / longest
    return max(1, round(width * scale)), max(1, round(height * scale))


def unique_output_path(source: Path, output_format: str) -> Path:
    output_dir = source.parent / "_dsh-ready"
    suffix = FORMAT_SUFFIX[output_format]
    base = f"{source.stem}_DSH-READY"
    candidate = output_dir / f"{base}{suffix}"
    index = 2
    while candidate.exists():
        candidate = output_dir / f"{base}-{index}{suffix}"
        index += 1
    return candidate


def jpeg_metadata(image: Image.Image) -> dict[str, object]:
    metadata: dict[str, object] = {}
    if image.info.get("icc_profile"):
        metadata["icc_profile"] = image.info["icc_profile"]
    if image.info.get("dpi"):
        metadata["dpi"] = image.info["dpi"]
    try:
        exif = image.getexif()
        if exif:
            exif[ORIENTATION_TAG] = 1
            metadata["exif"] = exif.tobytes()
    except (AttributeError, OSError, ValueError):
        pass
    return metadata


def common_metadata(image: Image.Image) -> dict[str, object]:
    metadata: dict[str, object] = {}
    if image.info.get("icc_profile"):
        metadata["icc_profile"] = image.info["icc_profile"]
    if image.info.get("dpi"):
        metadata["dpi"] = image.info["dpi"]
    return metadata


def encode_jpeg(image: Image.Image, metadata: dict[str, object], quality: int) -> bytes:
    if image.mode not in {"RGB", "L"}:
        image = image.convert("RGB")
    buffer = io.BytesIO()
    image.save(
        buffer,
        format="JPEG",
        quality=quality,
        subsampling=0,
        optimize=True,
        progressive=True,
        **metadata,
    )
    return buffer.getvalue()


def encode_png(image: Image.Image, metadata: dict[str, object]) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True, compress_level=9, **metadata)
    return buffer.getvalue()


def encode_webp(image: Image.Image, quality: int) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="WEBP", quality=quality, method=6)
    return buffer.getvalue()


def prepare_bytes(
    source: Path,
    inspection: Inspection,
    max_edge: int,
    max_bytes: int,
    png_to_jpg: bool,
) -> tuple[bytes, str, tuple[int, int], str, Image.Image]:
    with Image.open(source) as opened:
        opened.load()
        metadata_jpeg = jpeg_metadata(opened)
        metadata_common = common_metadata(opened)
        working = ImageOps.exif_transpose(opened).copy()

    output_format = "JPEG" if inspection.image_format == "PNG" and png_to_jpg else inspection.image_format
    if output_format == "JPEG" and has_alpha(working):
        background = Image.new("RGB", working.size, "white")
        alpha = working.getchannel("A") if "A" in working.getbands() else None
        background.paste(working.convert("RGB"), mask=alpha)
        working = background

    target_size = scaled_size(working.width, working.height, max_edge)
    if target_size != working.size:
        working = working.resize(target_size, Image.Resampling.LANCZOS)

    if output_format == "JPEG":
        for quality in JPEG_QUALITIES:
            encoded = encode_jpeg(working, metadata_jpeg, quality)
            if len(encoded) <= max_bytes:
                return encoded, output_format, working.size, f"等比例缩放；JPEG Quality={quality}", working
        # Preserve a reasonable quality floor; reduce resolution further instead.
        while max(working.size) > MIN_EDGE:
            next_edge = max(MIN_EDGE, math.floor(max(working.size) * 0.9))
            next_size = scaled_size(working.width, working.height, next_edge)
            if next_size == working.size:
                break
            working = working.resize(next_size, Image.Resampling.LANCZOS)
            for quality in JPEG_QUALITIES:
                encoded = encode_jpeg(working, metadata_jpeg, quality)
                if len(encoded) <= max_bytes:
                    return encoded, output_format, working.size, f"等比例缩放；JPEG Quality={quality}", working
        return encoded, output_format, working.size, "已尽量缩小，但仍超过安全大小", working

    if output_format == "PNG":
        encoded = encode_png(working, metadata_common)
        while len(encoded) > max_bytes and max(working.size) > MIN_EDGE:
            next_edge = max(MIN_EDGE, math.floor(max(working.size) * 0.9))
            next_size = scaled_size(working.width, working.height, next_edge)
            if next_size == working.size:
                break
            working = working.resize(next_size, Image.Resampling.LANCZOS)
            encoded = encode_png(working, metadata_common)
        return encoded, output_format, working.size, "等比例缩放；PNG 无损编码并保留透明通道", working

    encoded = b""
    selected_quality = WEBP_QUALITIES[-1]
    for quality in WEBP_QUALITIES:
        encoded = encode_webp(working, quality)
        selected_quality = quality
        if len(encoded) <= max_bytes:
            break
    while len(encoded) > max_bytes and max(working.size) > MIN_EDGE:
        next_edge = max(MIN_EDGE, math.floor(max(working.size) * 0.9))
        next_size = scaled_size(working.width, working.height, next_edge)
        if next_size == working.size:
            break
        working = working.resize(next_size, Image.Resampling.LANCZOS)
        for quality in WEBP_QUALITIES:
            encoded = encode_webp(working, quality)
            selected_quality = quality
            if len(encoded) <= max_bytes:
                break
    return encoded, output_format, working.size, f"等比例缩放；WebP Quality={selected_quality}", working


def write_new_file(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.parent / f".{path.name}.{uuid.uuid4().hex}.tmp"
    try:
        with temporary.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if path.exists():
            raise FileExistsError(f"输出文件已存在：{path}")
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def psnr(reference: Image.Image, output: Image.Image) -> float | None:
    reference_rgb = reference.convert("RGB")
    output_rgb = output.convert("RGB")
    if reference_rgb.size != output_rgb.size:
        return None
    # Histogram-based mean squared error avoids a NumPy dependency.
    from PIL import ImageChops

    diff = ImageChops.difference(reference_rgb, output_rgb)
    histogram = diff.histogram()
    squares = sum((index % 256) ** 2 * count for index, count in enumerate(histogram))
    samples = reference_rgb.width * reference_rgb.height * 3
    if squares == 0:
        return math.inf
    mse = squares / samples
    return 20 * math.log10(255.0 / math.sqrt(mse))


def verify_output(
    output: Path,
    original: Inspection,
    reference: Image.Image,
    max_edge: int,
    max_bytes: int,
) -> OutputCheck:
    with Image.open(output) as probe:
        output_format = (probe.format or "").upper()
        probe.verify()
    with Image.open(output) as image:
        image.load()
        width, height = image.size
        score = psnr(reference, image)
    ratio_original = original.width / original.height
    ratio_output = width / height
    ratio_ok = abs(ratio_original - ratio_output) / ratio_original <= 0.001
    size = output.stat().st_size
    return OutputCheck(
        width=width,
        height=height,
        bytes=size,
        image_format=output_format,
        ratio_ok=ratio_ok,
        edge_ok=max(width, height) <= max_edge,
        bytes_ok=size <= max_bytes,
        psnr_db=score,
    )


def process_one(
    source: Path,
    max_edge: int,
    max_bytes: int,
    png_to_jpg: bool,
    dry_run: bool,
) -> ProcessResult:
    try:
        original = inspect_image(source)
    except ValueError as exc:
        return ProcessResult(source, None, "未处理", None, None, False, str(exc))

    original_stat = source.stat()
    needs_processing = original.longest_edge > max_edge or original.bytes > max_bytes
    if not needs_processing:
        return ProcessResult(
            source,
            original,
            "无需处理",
            None,
            None,
            True,
            "原图已满足 DSH 安全目标；未生成副本",
        )

    if dry_run:
        return ProcessResult(
            source,
            original,
            "仅检测，未写入",
            None,
            None,
            False,
            "需要等比例缩小或压缩",
        )

    try:
        data, output_format, _, action, reference = prepare_bytes(
            source, original, max_edge, max_bytes, png_to_jpg
        )
        output = unique_output_path(source, output_format)
        write_new_file(output, data)
        check = verify_output(output, original, reference, max_edge, max_bytes)
        source_unchanged = (
            source.exists()
            and source.stat().st_size == original_stat.st_size
            and source.stat().st_mtime_ns == original_stat.st_mtime_ns
            and sha256_file(source) == original.sha256
        )
        score_ok = check.psnr_db is None or math.isinf(check.psnr_db) or check.psnr_db >= 35.0
        ready = check.ready and source_unchanged and score_ok
        reasons: list[str] = []
        if not source_unchanged:
            reasons.append("原文件校验发生变化")
        if not check.ratio_ok:
            reasons.append("宽高比自检失败")
        if not check.edge_ok:
            reasons.append("最长边仍超过安全目标")
        if not check.bytes_ok:
            reasons.append("文件仍超过安全大小")
        if not score_ok:
            reasons.append("自动质量指标低于 35 dB")
        reason = "；".join(reasons) if reasons else "输出自检通过；原文件 SHA-256、大小和时间戳未改变"
        return ProcessResult(source, original, action, output, check, ready, reason)
    except Exception as exc:  # Report only; never attempt repair of malformed input.
        return ProcessResult(source, original, "处理失败", None, None, False, str(exc))


def collect_inputs(path: Path, recursive: bool) -> list[Path]:
    if path.is_file():
        return [path]
    if not path.is_dir():
        return []
    iterator: Iterable[Path] = path.rglob("*") if recursive else path.iterdir()
    return sorted(
        (
            candidate
            for candidate in iterator
            if candidate.is_file()
            and candidate.suffix.lower() in SUPPORTED_SUFFIXES
            and "_dsh-ready" not in candidate.parts
            and not candidate.stem.endswith("_DSH-READY")
        ),
        key=lambda value: str(value).casefold(),
    )


def print_result(result: ProcessResult) -> None:
    print(f"原文件：{result.source}")
    if result.original is None:
        print("原尺寸：无法读取")
        print(f"原大小：{format_bytes(result.source.stat().st_size) if result.source.exists() else '无法读取'}")
    else:
        print(
            f"原尺寸：{result.original.width} × {result.original.height} px；"
            f"最长边 {result.original.longest_edge} px；格式 {result.original.image_format}"
        )
        print(f"原大小：{format_bytes(result.original.bytes)}")
    print(f"处理：{result.action}")
    if result.check is None:
        print("新尺寸：—")
        print("新大小：—")
    else:
        quality = ""
        if result.check.psnr_db is not None:
            quality = "; PSNR ∞" if math.isinf(result.check.psnr_db) else f"；PSNR {result.check.psnr_db:.2f} dB"
        print(
            f"新尺寸：{result.check.width} × {result.check.height} px；"
            f"最长边 {max(result.check.width, result.check.height)} px{quality}"
        )
        print(f"新大小：{format_bytes(result.check.bytes)}")
    print(f"输出路径：{result.output if result.output is not None else '—'}")
    print(f"DSH状态：{'READY' if result.ready else 'NOT READY'}")
    print(f"原因：{result.reason}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="检测并生成符合 DSH 图片附件限制的安全副本。"
    )
    parser.add_argument("input", type=Path, help="明确指定的图片文件或文件夹")
    parser.add_argument("--recursive", action="store_true", help="递归处理指定文件夹；默认仅当前层")
    parser.add_argument("--dry-run", action="store_true", help="只检测，不生成文件")
    parser.add_argument("--png-to-jpg", action="store_true", help="明确允许 PNG 转白底 JPG；默认关闭")
    parser.add_argument("--max-edge", type=int, default=DEFAULT_MAX_EDGE, help="安全最长边，默认 1800")
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES, help="安全文件大小，默认 3400000 bytes")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.max_edge < MIN_EDGE or args.max_edge > 2000:
        print("错误：--max-edge 必须在 320 到 2000 之间", file=sys.stderr)
        return 2
    if args.max_bytes <= 0 or args.max_bytes > 3_670_016:
        print("错误：--max-bytes 必须在 1 到 3670016 之间", file=sys.stderr)
        return 2

    source = args.input.expanduser().resolve()
    files = collect_inputs(source, args.recursive)
    if source.is_dir():
        print(f"发现文件数量：{len(files)}")
    if not files:
        print("未发现支持的图片文件", file=sys.stderr)
        return 2

    results = [
        process_one(file, args.max_edge, args.max_bytes, args.png_to_jpg, args.dry_run)
        for file in files
    ]
    for index, result in enumerate(results):
        if index:
            print()
        print_result(result)
    return 0 if all(result.ready for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
