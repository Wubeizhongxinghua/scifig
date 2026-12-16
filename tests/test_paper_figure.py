"""Run from the checkout root with python -m unittest discover -s tests."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scripts import paper_figure as pf


class PaperTest(unittest.TestCase):
    def setUp(self):
        self.ctx = plt.style.context(pf.STYLE)
        self.ctx.__enter__()
        self.addCleanup(self.ctx.__exit__, None, None, None)
        self.fig, self.ax = plt.subplots(figsize=(89 * pf.MM, 60 * pf.MM))
        self.addCleanup(plt.close, self.fig)
        self.ax.set_ylim(-2, 8)

    def test_ties_order_and_gaps(self):
        v = np.array([[1., np.nan, 3.], [1., 4., 4.], [1.01, 6., 3.], [1., 5., 4.]])
        x = pf.paired(self.ax, v, list("ABC"), pf.RELATED[:3], summary=False)
        self.assertTrue(np.array_equal(np.isnan(x), np.isnan(v)))
        for line, xs, ys in zip(self.ax.lines[:len(v)], x, v):
            np.testing.assert_allclose(line.get_xdata(), xs)
            np.testing.assert_allclose(line.get_ydata(), ys)
        for col, dots in enumerate(self.ax.lines[len(v):]):
            xy = np.array([x[:, col], v[:, col]]).T
            xy = xy[np.isfinite(xy[:, 1])]
            np.testing.assert_allclose(dots.get_xydata(), xy)
            px = self.ax.transData.transform(xy)
            distances = [np.linalg.norm(a-b) for i, a in enumerate(px) for b in px[:i]]
            self.assertGreater(min(distances) * 72 / self.fig.dpi, 3.3)

    def test_available_mean_and_sample_sd(self):
        pf.paired(self.ax, [[1, np.nan, np.nan], [5, 2, np.nan]], list("ABC"), pf.RELATED[:3])
        self.assertEqual(len(self.ax.containers), 2)
        one, two = self.ax.containers
        self.assertFalse(two.has_yerr)
        self.assertAlmostEqual(two.lines[0].get_ydata()[0], 2.)
        segment = one.lines[2][0].get_segments()[0]
        np.testing.assert_allclose(segment[:, 1], [3-np.sqrt(8), 3+np.sqrt(8)])

    def test_no_silent_overlap(self):
        with self.assertRaisesRegex(ValueError, "collide"):
            pf.paired(self.ax, np.ones((50, 3)), list("ABC"), pf.RELATED[:3])

    def test_marks_at_limits(self):
        self.ax.set_ylim(0, 3)
        pf.paired(self.ax, [[0, 1], [0, 2], [0, 3]], ["A", "B"], pf.RELATED[:2])
        dots = [line for line in self.ax.lines if line.get_marker() == "o"]
        self.assertEqual(len(dots), 4)
        self.assertTrue(all(not line.get_clip_on() for line in dots))
        for marks in self.ax.containers:
            _, caps, bars = marks.lines
            self.assertTrue(all(not line.get_clip_on() for line in (*caps, *bars)))

    def test_range(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            pf.paired(self.ax, [[1, 9]], ["A", "B"], pf.RELATED[:2])
        with self.assertRaisesRegex(ValueError, "SD"):
            pf.paired(self.ax, [[-1, 2], [7, 4]], ["A", "B"], pf.RELATED[:2])

    def test_inputs(self):
        for v in [[], [[1]], [[np.inf, 0]], [[0, 1, 2]]]:
            with self.assertRaises(ValueError):
                pf.paired(self.ax, v, ["A", "B"], pf.RELATED[:2])

    def test_palette(self):
        self.assertEqual(pf.cell_ink(pf.ROSE(0.)), "black")
        self.assertEqual(pf.cell_ink(pf.ROSE(1.)), "white")
        colors = pf.ROSE(np.linspace(0, 1, 128))[:, :3]
        self.assertTrue(np.all(np.diff(colors @ [.2126, .7152, .0722]) < 0))

    def test_page(self):
        self.ax.set_ylabel("Time (ms)")
        with TemporaryDirectory() as temp, matplotlib.rc_context({"savefig.bbox": "tight"}):
            pf.save(self.fig, Path(temp) / "test")
            img = plt.imread(Path(temp) / "test.png")
            np.testing.assert_allclose(img.shape[:2], np.array([60, 89]) * pf.MM * 350, atol=1)
            pdf = (Path(temp) / "test.pdf").read_bytes()
            self.assertIn(b"/FontFile2", pdf)
            self.assertNotIn(b"/Type3", pdf)
