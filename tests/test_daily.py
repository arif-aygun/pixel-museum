import os
import sys
import unittest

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


if __name__ == "__main__":
    unittest.main()
