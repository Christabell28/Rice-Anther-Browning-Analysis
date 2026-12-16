import unittest
import numpy as np
from manual_browning_analysis import severity, quantify, polygon_mask

class MeasurementTests(unittest.TestCase):
    def test_thresholds(self):
        for p,s in [(0,0),(0.001,1),(25,1),(25.001,2),(50,2),(50.001,3),(75,3),(75.001,4),(100,4)]:
            self.assertEqual(severity(p),s)
    def test_clipping(self):
        t=np.array([[1,1],[0,0]],bool)
        b=np.array([[1,0],[1,1]],bool)
        self.assertEqual(quantify(t,b)[:4],(2,1,50.0,2))
    def test_empty(self):
        with self.assertRaises(ValueError):
            quantify(np.zeros((2,2)),np.zeros((2,2)))
    def test_polygon(self):
        self.assertEqual(polygon_mask((5,5),[(1,1),(3,1),(3,3),(1,3)]).sum(),9)

if __name__ == "__main__":
    unittest.main()
