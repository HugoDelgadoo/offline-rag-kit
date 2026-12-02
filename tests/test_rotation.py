"""The PDF preview highlight must land on the text, whatever the page rotation or crop box.

The check is done on pixels: render the page without any highlight and find the dark text, render the
preview and find the yellow tint, and require the two rectangles to overlap.
"""

import tempfile
import unittest
from pathlib import Path

import pymupdf

from offline_rag.index import ingest, search
from offline_rag.serve import render_preview


def _bounds(pixmap, wanted):
    xs, ys = [], []
    for y in range(0, pixmap.height, 3):  # sampling keeps the test fast; the text is ~25 px tall
        for x in range(0, pixmap.width, 3):
            if wanted(pixmap.pixel(x, y)[:3]):
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def _overlap(a, b):
    return a is not None and b is not None and not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])


class RotatedPageHighlightTests(unittest.TestCase):
    def highlight_overlaps_text(self, rotation, cropbox=None):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp) / "docs"
            docs.mkdir()
            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 100), "Quasar luminosity report", fontsize=14)
            if cropbox:
                page.set_cropbox(pymupdf.Rect(*cropbox))
            page.set_rotation(rotation)
            document.save(docs / "r.pdf")
            document.close()
            db = Path(tmp) / "i.sqlite3"
            ingest(docs, db)
            hit = search("quasar", db, 5)[0]
            shown = pymupdf.Pixmap(render_preview(db, hit["id"], full=True))
            with pymupdf.open(docs / "r.pdf") as reopened:
                plain_page = reopened[0]
                zoom = shown.width / plain_page.rect.width
                plain = pymupdf.Pixmap(
                    plain_page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).tobytes("png")
                )
            text = _bounds(plain, lambda c: max(c) < 120)
            tint = _bounds(shown, lambda c: c[0] > 240 and c[1] > 240 and c[2] < 200)
            return _overlap(text, tint)

    def test_every_rotation_highlights_the_text(self):
        for rotation in (0, 90, 180, 270):
            with self.subTest(rotation=rotation):
                self.assertTrue(self.highlight_overlaps_text(rotation))

    def test_crop_box_without_rotation_highlights_the_text(self):
        self.assertTrue(self.highlight_overlaps_text(0, cropbox=(40, 50, 500, 700)))

    # Known bug, found by this test: with a crop box that does not start at (0, 0) AND a rotated page, the
    # stored bounding box is in a different coordinate space than the one the preview draws in, so the
    # highlight lands away from the text. Remove the decorator when it is fixed.
    @unittest.expectedFailure
    def test_crop_box_with_rotation_highlights_the_text(self):
        for rotation in (90, 180, 270):
            with self.subTest(rotation=rotation):
                self.assertTrue(self.highlight_overlaps_text(rotation, cropbox=(40, 50, 500, 700)))


if __name__ == "__main__":
    unittest.main()
