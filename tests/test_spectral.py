"""Run with python -m unittest discover -s tests. No network or provider required."""
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Engine'))
import spectral as dsp


class SpectralTests(unittest.TestCase):
    def test_feature_medians_match_reference(self):
        for rows in (5, 16, 35, 136):
            a = np.random.default_rng(rows).random((rows, 139), dtype='f')
            for size, w, axis in [((9, 1), 9, 0), ((1, 11), 11, 1)]:
                reference = ndimage.median_filter(a, size=size)
                np.testing.assert_array_equal(dsp._median_slices(a, w, axis), reference)

    def test_block_edges_match_full_padding(self):
        for n in (8192, 9973, 312400):
            x = np.arange(n * 2, dtype='f').reshape(n, 2)
            padded = np.pad(x, ((dsp.N, dsp.N), (0, 0)))
            frames = np.lib.stride_tricks.sliding_window_view(padded, dsp.N, axis=0)[::dsp.H]
            for i in range(0, len(frames), 96):
                lo, hi = max(0, i - 20), min(len(frames), i + 116)
                np.testing.assert_array_equal(dsp._frames(x, lo, hi), frames[lo:hi])

    def test_feature_subset(self):
        z = np.random.default_rng(42).standard_normal((12, 2, 2049), dtype='f')
        z = z + 1j * z[:, ::-1] * 0.3
        all_features = dsp.features(z)
        for key in all_features:
            subset = dsp.features(z, {key})
            np.testing.assert_array_equal(subset[key], all_features[key])
            self.assertLessEqual(set(subset), {'mag', 'f', key})

    def test_no_shadowing_of_skipped_inputs(self):
        with self.assertRaises(ValueError):
            dsp.program(dict(kind='music', variables=[['tone', '1']], layers=[['Part', '1']]))

    def test_finite_exact_length_and_reconstruction(self):
        x = np.random.default_rng(12).normal(0, .04, (132137, 2)).astype('f')
        song = dsp.context(x)
        for layers in [
            [['Low', 'gauss(f, 140, 50)'], ['Rest', '0.1']],
            [['Voice', 'tone * confidence * novel'], ['Backing', '0.05 + repeat']],
            [['Zero', '0'], ['Other', '0']],
        ]:
            y = dsp.render(x, dict(kind='music', layers=layers, variables=[]), song=song)
            self.assertEqual(y.shape, (2, *x.shape))
            self.assertTrue(np.all(np.isfinite(y)))
            np.testing.assert_allclose(y.sum(0), x, rtol=0, atol=1e-6)


if __name__ == '__main__':
    unittest.main()
