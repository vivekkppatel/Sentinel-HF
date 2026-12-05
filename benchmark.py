"""Exposure-matched equal-weight basket, lagged exposure, self-financing costs."""
import numpy as np
import pandas as pd

def matched(prices, exposure, bps=10):
    if not prices.index.equals(exposure.index) or prices.empty or prices.columns.has_duplicates or not prices.index.is_unique or not prices.index.is_monotonic_increasing: raise ValueError('alignment')
    if not np.isfinite(prices.to_numpy()).all() or (prices<=0).any().any() or not np.isfinite(exposure).all() or not exposure.between(0,1).all() or not np.isfinite(bps) or not 0<=bps<=100: raise ValueError('inputs')
    w=np.zeros(prices.shape[1]); cash=1.; nav=1.; rows=[]
    for i in range(len(prices)):
        old=nav
        if i: w*=prices.iloc[i].to_numpy()/prices.iloc[i-1].to_numpy()
        gross=cash+w.sum(); nav*=gross; w/=gross
        target=np.full(len(w), exposure.iloc[i-1]/len(w) if i else 0.)
        factor=1.; rate=bps/10000
        for _ in range(30): factor=1-rate*np.abs(target*factor-w).sum()
        turnover=np.abs(target*factor-w).sum(); nav*=factor; w=target; cash=1-w.sum()
        rows.append((nav,nav/old-1,turnover,1-factor,w.sum()))
    return pd.DataFrame(rows,index=prices.index,columns=['nav','net_return','turnover','cost','exposure'])
