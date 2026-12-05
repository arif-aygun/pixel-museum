import datetime as dt
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
import pixel_art_of_the_day as pm


class Geometry(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual(pm.ART, 88)
        self.assertEqual(pm.GRID, pm.ART + 2 * pm.FRAME)
        self.assertEqual(pm.GRID * pm.SCALE, 576)
        small = pm.downsample(Image.new("RGB", (500, 625), (10, 20, 30)))
        self.assertEqual(small.size, (pm.ART, pm.ART))
        out = pm.pixelate(small)
        self.assertEqual(out.size, (pm.GRID * pm.SCALE, pm.GRID * pm.SCALE))

    def test_frame_rings_and_art_position(self):
        art = Image.new("RGB", (pm.ART, pm.ART), (1, 2, 3))
        framed = pm.add_frame(art)
        self.assertEqual(framed.size, (pm.GRID, pm.GRID))
        for i, col in enumerate(pm.FRAME_RINGS):
            self.assertEqual(framed.getpixel((i, pm.GRID // 2)), col)
            self.assertEqual(framed.getpixel((pm.GRID - 1 - i, i)), col)
        self.assertEqual(framed.getpixel((pm.FRAME, pm.FRAME)), (1, 2, 3))
        self.assertEqual(framed.getpixel((pm.GRID - 1 - pm.FRAME, pm.GRID - 1 - pm.FRAME)), (1, 2, 3))

    def test_colour_budget(self):
        noisy = Image.effect_noise((pm.ART, pm.ART), 80).convert("RGB")
        out = pm.pixelate(noisy)
        art_colors = {c for _, c in out.getcolors(1 << 16)} - set(pm.FRAME_RINGS)
        self.assertLessEqual(len(art_colors), pm.COLORS)


class SeenIds(unittest.TestCase):
    def test_parses_ids_and_ignores_today(self):
        entries = [
            {"day": "2026-12-05", "source": "https://www.metmuseum.org/art/collection/search/111"},
            {"day": "2026-12-04", "source": "https://www.metmuseum.org/art/collection/search/222/"},
            {"day": "2026-12-03", "source": ""},
            {"day": "2026-12-02"},
            {"day": "2026-12-01", "source": "https://example.org/not-a-number"},
        ]
        self.assertEqual(pm.seen_object_ids(entries, today=dt.date(2026, 12, 5)), {222})


class PickArtwork(unittest.TestCase):
    def _fake(self, ids_by_offset):
        def search(offset, limit):
            if limit == 1 and offset == 0 and "total" not in self._done:
                self._done.add("total")
                return {"total": len(ids_by_offset)}
            return {"objectIDs": [ids_by_offset[offset % len(ids_by_offset)]]}

        def get_json(url):
            oid = int(url.rsplit("/", 1)[1])
            return {"objectID": oid, "isPublicDomain": True, "primaryImageSmall": "x",
                    "classification": "Paintings"}
        return search, get_json

    def setUp(self):
        self._done = set()

    def test_skips_seen_objects(self):
        search, get_json = self._fake(list(range(1000, 1050)))
        day = dt.date(2026, 12, 5)
        with mock.patch.object(pm, "search", search), mock.patch.object(pm, "get_json", get_json):
            first = pm.pick_artwork(day)["objectID"]
            self._done.clear()
            second = pm.pick_artwork(day, exclude={first})["objectID"]
        self.assertNotEqual(first, second)

    def test_deterministic_for_same_day(self):
        search, get_json = self._fake(list(range(1000, 1050)))
        day = dt.date(2026, 12, 5)
        with mock.patch.object(pm, "search", search), mock.patch.object(pm, "get_json", get_json):
            a = pm.pick_artwork(day, exclude={1001})["objectID"]
            self._done.clear()
            b = pm.pick_artwork(day, exclude={1001})["objectID"]
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
