# Convert Image Formats and Sizes

A small CLI tool for batch-converting images between common formats (PNG, JPEG,
WEBP, BMP, GIF, TIFF), resizing them, and compressing them — built on
[Pillow](https://python-pillow.org/).

## Install

```bash
pip install -r requirements.txt
```

## Usage

Convert a single image to WEBP:

```bash
python -m imgconvert.cli photo.png -f webp -o converted/
```

Batch-convert a whole directory of images to JPEG, capping the longest side at
1600px and compressing at quality 80:

```bash
python -m imgconvert.cli ./photos -f jpg --max-dimension 1600 -q 80 -o ./photos-web
```

Resize every image in a directory (recursively) to an exact size, keeping the
original format:

```bash
python -m imgconvert.cli ./photos -r --resize 800x600 -o ./photos-resized
```

### Options

| Flag | Description |
| --- | --- |
| `input` | An image file or a directory of images (positional). |
| `-f`, `--format` | Target format: `png`, `jpg`, `jpeg`, `webp`, `bmp`, `gif`, `tiff`. Defaults to each file's original format. |
| `--resize WIDTHxHEIGHT` | Resize to an exact size. |
| `--max-dimension N` | Shrink so neither side exceeds `N` px, preserving aspect ratio. |
| `-q`, `--quality` | JPEG/WEBP quality, 1-100 (default: 85). |
| `-o`, `--output-dir` | Output directory (default: `./converted`). |
| `-r`, `--recursive` | Recurse into subdirectories when `input` is a directory. |

## Tests

```bash
python -m unittest discover tests
```

## Status

Working: format conversion, exact resize, aspect-ratio-preserving max-dimension
resize, quality/compression control, batch + recursive directory processing.

Next up: a `--strip-metadata` flag (EXIF/GPS removal) and a `--watch` mode for
converting new files dropped into a folder.
