import unittest
import numpy as np
import pandas as pd
from controlled import run
class Tests(unittest.TestCase):
    def panel(self):
        return pd.DataFrame({'A':100*1.001**np.arange(100),'B':100*1.002**np.arange(100)},index=pd.bdate_range('2020-01-01',periods=100))
    def test_cap(self): self.assertLessEqual(run(self.panel(),lookback=5).max_weight.max(),.05)
    def test_cost(self): self.assertLess(run(self.panel(),20,5).nav.iloc[-1],run(self.panel(),0,5).nav.iloc[-1])
    def test_future(self):
        p=self.panel(); a=run(p,lookback=5); p.iloc[70:]*=2; pd.testing.assert_frame_equal(a.iloc[:70],run(p,lookback=5).iloc[:70])
    def test_halt(self):
        p=self.panel(); p.iloc[40:]*=.5; r=run(p,lookback=5); self.assertTrue(r.halted.iloc[40:].all()); self.assertEqual(r.exposure.iloc[40:].max(),0)
    def test_invalid(self):
        p=self.panel(); p.iloc[0,0]=np.nan
        with self.assertRaises(ValueError): run(p)
    def test_cash(self): self.assertEqual(run(self.panel()*0+100,lookback=5).nav.iloc[-1],1)
    def test_warmup(self): self.assertEqual(run(self.panel(),lookback=30).exposure.iloc[:31].max(),0)
    def test_accounting(self):
        r=run(self.panel(),20,5); np.testing.assert_allclose(r.nav,(1+r.net_return).cumprod()); np.testing.assert_allclose(r.cost,r.turnover*.002,atol=1e-12)
if __name__=='__main__': unittest.main()
