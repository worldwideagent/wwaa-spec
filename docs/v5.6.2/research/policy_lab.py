"""Counterfactual diagnostic and circulation examples. Never posts to a ledger."""
from decimal import Decimal as D
from pathlib import Path
from replay import signal
from itertools import product
from collections import Counter
import csv, json
out=Path(__file__).resolve().parent
def check(ok):
    if not ok: raise AssertionError
def original(g,p):
    high=g>105 or p<90
    low=g<95 or p>110
    return 'BOTH' if high and low else 'EXPAND' if high else 'CONTRACT' if low else 'HOLD'
def review(g,p,pressure='unknown'):
    return signal(g,100,p,ref=100,scarce=pressure=='scarce',idle=pressure=='idle',
                  capacity=pressure=='capacity',valid=pressure!='missing')
def triggers(series):
    """>=3 consecutive valid end-of-day observations. Days after flag require 7 quiet days."""
    last=''; streak=0; blocked=0; flags=[]
    for day,(g,p,pr) in enumerate(series,1):
        state=review(g,p,pr)
        if day<=blocked or state not in ('TIGHT_REVIEW','LOOSE_REVIEW'):
            last=''; streak=0
            continue
        streak=streak+1 if last==state else 1
        last=state
        if streak==3:
            flags.append(day)
            last=''; streak=0; blocked=day+7
    return flags
def delivery(award,fraction,days,lag):
    """Daily end-of-period transfer, recipients retain all else. No additional creation."""
    delivered=max(days-lag,0)*award*fraction
    in_transit=min(days,lag)*award*fraction
    retained=days*award*(1-fraction)
    check(delivered+retained+in_transit==days*award)
    return tuple(int(x) for x in (delivered,in_transit,retained))
if __name__=='__main__':
    grid=list(product(range(80,121),range(80,121)))
    counts=Counter(original(*pair) for pair in grid)
    check(counts=={'BOTH':300,'EXPAND':575,'CONTRACT':575,'HOLD':231})
    states=['scarce','idle','capacity','unknown','missing']
    with open(out/'policy_grid.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['need_percent_of_stock','price_percent_of_reference','original_two_triggers']+states)
        for g,p in grid:
            r=[review(g,p,v) for v in states]
            w.writerow([g,p,original(g,p)]+r)
            check(r[2]=='CAPACITY_REVIEW' and r[4]=='UNKNOWN')
            if original(g,p)=='BOTH': check(r[0]==r[1]==r[3]=='MIXED')
    t=(110,85,'scarce'); l=(90,115,'idle'); u=(110,85,'missing')
    check(triggers([t,t,u,t,t,t])==[6])
    check(triggers([l]*13)==[3,13])
    check(triggers([l,t]*12)==[])
    check(triggers([t,l,l,l])==[4])
    flows=[]
    with open(out/'reach.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['fraction','lag_days','payer_received','in_transit','recipient_retained'])
        for frac in [D(0),D('.2'),D(1)]:
            for lag in [0,7,30]:
                flows.append([str(frac),lag,*delivery(5000,frac,30,lag)])
                w.writerow(flows[-1])
    check(flows[4]==['0.2',7,23000,7000,120000])
    print(json.dumps(dict(grid_points=len(grid),trigger_counts=counts,contexts=len(states),dwell_cases=4,incidence_cases=len(flows)),indent=2))
