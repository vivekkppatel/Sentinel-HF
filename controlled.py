"""Research only. Close-to-close marking, prior-close signals, persistent halt.
Inputs must be aligned positive total-return levels; no broker or live mode.
"""
import numpy as np
import pandas as pd
from risk import gate

def run(prices, bps=10, lookback=252):
    if not isinstance(prices.index,pd.DatetimeIndex) or not prices.index.is_unique or not prices.index.is_monotonic_increasing or prices.columns.has_duplicates or prices.empty or not np.isfinite(prices.to_numpy()).all() or (prices<=0).any().any():
        raise ValueError('invalid price panel')
    if not np.isfinite(bps) or not 0<=bps<=100 or not isinstance(lookback,int) or lookback<1: raise ValueError('settings')
    w=np.zeros(len(prices.columns)); cash=1.; nav=peak=1.; halted=False; rows=[]
    signals=prices.pct_change(lookback)>0
    for i,date in enumerate(prices.index):
        old=nav
        if i:
            w*=prices.iloc[i].to_numpy()/prices.iloc[i-1].to_numpy()
        gross=cash+w.sum(); nav*=gross; w/=gross; cash/=gross
        peak=max(peak,nav); loss=max(0,1-nav/old); dd=1-nav/peak
        halted=halted or loss>=.01 or dd>=.05
        monthly=i>lookback and date.to_period('M')!=prices.index[i-1].to_period('M')
        target=np.zeros_like(w) if halted else (signals.iloc[i-1].to_numpy()*min(.05,1/len(w)) if monthly else np.minimum(w,.05))
        if not halted:
            ok,_=gate(dict(zip(prices.columns,target)),age_seconds=0,drawdown=dd,daily_loss=loss,paper=True)
            if not ok: halted=True; target=np.zeros_like(w)
        rate=bps/10000; factor=1.
        for _ in range(30): factor=1-rate*np.abs(target*factor-w).sum()
        turnover=np.abs(target*factor-w).sum(); nav*=factor; w=target.copy(); cash=1-w.sum()
        halted=halted or 1-nav/peak>=.05 or 1-nav/old>=.01
        rows.append((date,nav,nav/old-1,turnover,1-factor,w.sum(),w.max(),halted))
    return pd.DataFrame(rows,columns=['date','nav','net_return','turnover','cost','exposure','max_weight','halted']).set_index('date')
