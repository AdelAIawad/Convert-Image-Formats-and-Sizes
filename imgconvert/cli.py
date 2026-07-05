import argparse
import sys
from pathlib import Path

from .converter import SUPPORTED_FORMATS, convert_image, iter_image_files


def _parse_dimensions(value: str) -> tuple:
    if "x" not in value.lower():
        raise argparse.ArgumentTypeError("size must be WIDTHxHEIGHT, e.g. 800x600")
    width, height = value.lower().split("x", 1)
    try:
        return int(width), int(height)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("size must be WIDTHxHEIGHT, e.g. 800x600") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="imgconvert",
        description="Batch-convert, resize, and compress images between common formats.",
    )
    parser.add_argument("input", type=Path, help="An image file or a directory of images.")
    parser.add_argument(
        "-o", "--output-dir", type=Path, default=Path("converted"),
        help="Directory to write converted images into (default: ./converted)",
    )
    parser.add_argument(
        "-f", "--format", choices=sorted(SUPPORTED_FORMATS), default=None,
        help="Target format. Defaults to keeping each file's original format (useful for resize-only runs).",
    )
    parser.add_argument("--resize", type=_parse_dimensions, default=None, help="Exact target size, e.g. 800x600.")
    parser.add_argument(
        "--max-dimension", type=int, default=None,
        help="Shrink images so neither side exceeds this many pixels, preserving aspect ratio.",
    )
    parser.add_argument("-q", "--quality", type=int, default=85, help="JPEG/WEBP quality, 1-100 (default: 85).")
    parser.add_argument("-r", "--recursive", action="store_true", help="Recurse into subdirectories.")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if not args.input.exists():
        print(f"error: input path does not exist: {args.input}", file=sys.stderr)
        return 1

    files = list(iter_image_files(args.input, recursive=args.recursive))
    if not files:
        print(f"error: no supported image files found under {args.input}", file=sys.stderr)
        return 1

    converted = 0
    for src in files:
        dest = convert_image(
            src,
            args.output_dir,
            fmt=args.format,
            resize=args.resize,
            max_dimension=args.max_dimension,
            quality=args.quality,
        )
        print(f"{src} -> {dest}")
        converted += 1

    print(f"\nConverted {converted} file(s) into {args.output_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
