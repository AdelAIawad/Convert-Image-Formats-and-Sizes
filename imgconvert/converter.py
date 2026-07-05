"""Core image conversion, resizing, and compression logic."""

from pathlib import Path
from typing import Iterable, Optional, Tuple

from PIL import Image

SUPPORTED_FORMATS = {"png", "jpg", "jpeg", "webp", "bmp", "gif", "tiff"}

# Pillow's format name differs from common file extensions for a couple of cases.
_PIL_FORMAT_NAMES = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG",
    "webp": "WEBP",
    "bmp": "BMP",
    "gif": "GIF",
    "tiff": "TIFF",
}


def iter_image_files(path: Path, recursive: bool = False) -> Iterable[Path]:
    """Yield image files under ``path``. If ``path`` is a single file, yield just that file."""
    if path.is_file():
        yield path
        return

    pattern = "**/*" if recursive else "*"
    for candidate in sorted(path.glob(pattern)):
        if candidate.is_file() and candidate.suffix.lower().lstrip(".") in SUPPORTED_FORMATS:
            yield candidate


def convert_image(
    src: Path,
    dest_dir: Path,
    fmt: Optional[str] = None,
    resize: Optional[Tuple[int, int]] = None,
    max_dimension: Optional[int] = None,
    quality: int = 85,
) -> Path:
    """Convert a single image file, optionally resizing/compressing it.

    Returns the path to the written file.
    """
    fmt = (fmt or src.suffix.lstrip(".")).lower()
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported target format: {fmt!r}. Supported: {sorted(SUPPORTED_FORMATS)}")

    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{src.stem}.{fmt}"

    with Image.open(src) as img:
        # JPEG has no alpha channel, so flatten transparency onto white.
        if fmt in ("jpg", "jpeg") and img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        if resize:
            img = img.resize(resize, Image.LANCZOS)
        elif max_dimension:
            img = img.copy()
            img.thumbnail((max_dimension, max_dimension), Image.LANCZOS)

        save_kwargs = {}
        if fmt in ("jpg", "jpeg", "webp"):
            save_kwargs["quality"] = quality
            save_kwargs["optimize"] = True

        img.save(dest_path, _PIL_FORMAT_NAMES[fmt], **save_kwargs)

    return dest_path
