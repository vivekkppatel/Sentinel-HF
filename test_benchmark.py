import unittest
import pandas as pd
import numpy as np
from benchmark import matched
class Tests(unittest.TestCase):
    def setUp(self):
        self.p=pd.DataFrame({'a':[100,100,110,110],'b':[100,100,100,100]},index=pd.date_range('2020-01-01',periods=4)); self.e=pd.Series(.5,index=self.p.index)
    def test_lag(self):
        r=matched(self.p,self.e,0); self.assertEqual(r.exposure.iloc[0],0); self.assertAlmostEqual(r.net_return.iloc[2],.025)
    def test_cost(self):
        r=matched(self.p,self.e,10); self.assertAlmostEqual(r.cost.iloc[1],.0005/1.0005)
    def test_cash(self): self.assertTrue((matched(self.p,self.e*0).nav==1).all())
    def test_future(self):
        e=self.e.copy(); e.iloc[2:]=0; pd.testing.assert_frame_equal(matched(self.p,e).iloc[:3],matched(self.p,self.e).iloc[:3])
    def test_invalid(self):
        with self.assertRaises(ValueError): matched(self.p,self.e*3)
    def test_alignment(self):
        with self.assertRaises(ValueError): matched(self.p,self.e.iloc[1:])
