import csv
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from rc_filter import bode_points, cutoff, frequency_response, step_response

class ModelTests(unittest.TestCase):
    def test_cutoff_scales_with_components(self):
        fc = cutoff(1000, 1e-7)
        self.assertAlmostEqual(fc, 1591.5494309189535)
        self.assertAlmostEqual(cutoff(2000, 1e-7), fc/2)
        self.assertAlmostEqual(cutoff(1000, 2e-7), fc/2)

    def test_magnitude_and_phase(self):
        self.assertEqual(frequency_response(0, 1000), (0, 0))
        gain, phase = frequency_response(1000, 1000)
        self.assertAlmostEqual(gain, -3.01029995664)
        self.assertAlmostEqual(phase, -45)
        self.assertAlmostEqual(frequency_response(100000, 1000)[0], -40, places=2)

    def test_step_and_sample_grid(self):
        tau = .0001
        self.assertEqual(step_response(0, tau), 0)
        self.assertAlmostEqual(step_response(tau, tau), 1 - math.exp(-1))
        self.assertGreater(step_response(5*tau, tau), .99)
        points = bode_points(1000)
        self.assertEqual(len(points), 121)
        self.assertEqual([points[i][0] for i in [0,60,120]], [10,1000,100000])

    def test_cli_writes_parseable_csv_and_svg(self):
        source = Path(__file__).resolve().parent / 'rc_filter.py'
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'out'
            result = subprocess.run([sys.executable, source, '--r-ohm', '2000',
                                      '--c-uf', '0.1', '--out', out],
                                     capture_output=True, text=True, check=True)
            self.assertIn('795.775 Hz', result.stdout)
            with (out / 'bode.csv').open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 121)
            self.assertAlmostEqual(float(rows[60]['phase_deg']), -45)
            self.assertTrue(ElementTree.parse(out/'bode.svg').getroot().tag.endswith('svg'))

    def test_cli_rejects_nonfinite_and_nonpositive_values(self):
        source = Path(__file__).resolve().parent / 'rc_filter.py'
        for value in ['inf', 'nan', '0', '-1']:
            with self.subTest(value=value):
                run = subprocess.run([sys.executable, source, '--r-ohm', value],
                                     capture_output=True)
                self.assertEqual(run.returncode, 2)
