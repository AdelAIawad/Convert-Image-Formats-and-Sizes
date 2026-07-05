import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest
from PIL import Image

from imgconvert.converter import convert_image, iter_image_files


class ConvertImageTests(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path(__file__).resolve().parent / "_tmp"
        self.tmp_dir.mkdir(exist_ok=True)
        self.src = self.tmp_dir / "sample.png"
        Image.new("RGBA", (200, 100), (255, 0, 0, 128)).save(self.src, "PNG")
        self.out_dir = self.tmp_dir / "out"

    def tearDown(self):
        for f in self.tmp_dir.rglob("*"):
            if f.is_file():
                f.unlink()
        for d in sorted(self.tmp_dir.rglob("*"), reverse=True):
            if d.is_dir():
                d.rmdir()
        self.tmp_dir.rmdir()

    def test_format_conversion_flattens_transparency(self):
        dest = convert_image(self.src, self.out_dir, fmt="jpg")
        self.assertTrue(dest.exists())
        with Image.open(dest) as img:
            self.assertEqual(img.format, "JPEG")
            self.assertEqual(img.mode, "RGB")

    def test_exact_resize(self):
        dest = convert_image(self.src, self.out_dir, fmt="png", resize=(64, 64))
        with Image.open(dest) as img:
            self.assertEqual(img.size, (64, 64))

    def test_max_dimension_preserves_aspect_ratio(self):
        dest = convert_image(self.src, self.out_dir, fmt="png", max_dimension=50)
        with Image.open(dest) as img:
            self.assertLessEqual(max(img.size), 50)
            self.assertAlmostEqual(img.size[0] / img.size[1], 200 / 100, places=2)

    def test_iter_image_files_filters_by_extension(self):
        (self.tmp_dir / "notes.txt").write_text("not an image")
        found = list(iter_image_files(self.tmp_dir))
        self.assertIn(self.src, found)
        self.assertTrue(all(f.suffix.lower() != ".txt" for f in found))


if __name__ == "__main__":
    unittest.main()
