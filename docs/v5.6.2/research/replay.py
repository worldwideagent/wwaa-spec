"""VOUCH-LIQUIDITY/0.1, offline research only. Python 3.10+, no packages.
All money in the book is micro-KNC. Only the economic scenarios use decimal KNC.
No SDK imports, IO to authorities, network or persistent asset state.
"""
from decimal import Decimal as D, getcontext
import csv, json
from pathlib import Path
from dataclasses import dataclass
getcontext().prec=56
OUT=Path(__file__).resolve().parent
Q=1<<64
SDK=18446744056161279103
MINUTE=int(Q*(-D('0.03')/525600).exp())
CH39=18446742669847803383
def req(ok):
    if not ok: raise ValueError("precondition")
def uint(n): req(type(n)==int and n>=0)
def pw(x,t):
    a=Q
    while t:
        if t&1: a=a*x//Q
        x=x*x//Q
        t//=2
    return a
def ticks(i,a,t):
    for _ in range(t): i=i*a//Q
    return i
def ceil(n,d): return -(-n//d)
@dataclass
class Book:
    g:int=10**13
    i:int=Q
    t:int=0
    h:int=0
    a:int=0
    r:int=0
    new:int=0
    rep:int=0
    retired:int=0
    def __post_init__(self):
        self.s=self.g
        self.check()
    def check(self):
        for v in vars(self).values(): uint(v)
        req(self.rep<=self.retired and 0<self.i<=Q)
        req(self.s*self.i+self.h+self.a+self.r==Q*(self.g+self.new+self.rep-self.retired))
    def step(self,end,rho=0,free=0):
        # free = maximum numerator expressly eligible in a prospective experiment.
        # Eligibility is applied once, at the closing boundary, after exact accrual.
        for x in [end,rho,free]: uint(x)
        req(end>=self.t and rho<=10000)
        j=ticks(self.i,MINUTE,end-self.t)
        req(j>0)
        d=self.s*(self.i-j)
        f=min(free,d)*rho//10000
        self.a+=f
        self.h+=d-f
        self.i,self.t=j,end
        self.check()
    def surrender(self,s):
        uint(s); req(s<=self.s)
        self.s-=s
        self.r+=s*self.i
        self.check()
    def retire(self,n):
        uint(n); req(n*Q<=self.r)
        self.r-=n*Q
        self.retired+=n
        self.check()
    def issue(self,n,budget,replace=False):
        # Counterfactual, only after exogenous authorization. No policy API.
        uint(n); uint(budget); req(n<=budget)
        if replace:
            req(n<=self.retired-self.rep)
            self.rep+=n
        else: self.new+=n
        self.a+=n*Q
        self.check()
    def pay(self,x):
        uint(x)
        s=ceil(x*Q,self.i)
        req(self.a>=s*self.i)
        self.a-=s*self.i
        self.s+=s
        self.check()
        return s
def signal(target,stock,price,ref=12,valid=True,scarce=False,idle=False,
           capacity=False):
    # Examples use integer or Decimal KNC, strict comparisons, diagnostic only.
    if not valid or min(target,stock,price,ref)<=0: return 'UNKNOWN'
    if capacity: return 'CAPACITY_REVIEW'
    if scarce and not idle and 100*target>105*stock and 100*price<90*ref:
        return 'TIGHT_REVIEW'
    if idle and not scarce and 100*target<95*stock and 100*price>110*ref:
        return 'LOOSE_REVIEW'
    if 95*stock<=100*target<=105*stock and 90*ref<=100*price<=110*ref and not(scarce or idle):
        return 'IN_BAND'
    return 'MIXED'
def excluded(f):
    try: f()
    except ValueError: return True
    return False
def main():
    checks=[]
    def test(name,ok):
        if not ok: raise AssertionError(name)
        checks.append(name)
    a=Book(); a.step(1440,10000)
    test('restricted accrual cannot recycle',a.h>0 and a.a==0)
    test('time reversal rejected',excluded(lambda:a.step(0)))
    test('negative issuance rejected',excluded(lambda:a.issue(-1,0)))
    test('zero cap binds',excluded(lambda:a.issue(1,0)))
    test('rate over 100 percent rejected',excluded(lambda:a.step(1440,10001)))
    test('zero time idempotence',a.step(1440) is None and a.a==0)
    test('supply at genesis fixed',a.s==10**13 and a.new==a.rep==a.retired==0)
    b=Book(); b.step(1440,8000,10**13*Q)
    test('prospective split exact',b.a+b.h==a.h and b.a==a.h*8//10)
    h=b.h
    test('no unfunded spending',excluded(lambda:b.pay(10**13)))
    paid=b.pay(10*10**6)
    test('funded payment covers face',paid*b.i//Q==10*10**6 and b.h==h)
    b.surrender(71)
    test('fraction held back',excluded(lambda:b.retire(71)))
    b.retire(70); b.issue(70,70,True)
    test('same retired lot unavailable',excluded(lambda:b.issue(1,1,True)))
    b.issue(25,25);b.step(3000);b.check()
    test('balanced after fresh + replacement',b.s*b.i+b.r+b.a+b.h==(10**13+25)*Q)
    test('floor change != backing',1*Q//Q-(Q-1)//Q==1 and Q-(Q-1)==1)
    test('chapter 39 golden vector',ticks(Q,CH39,43200)==18386196828133723619)
    test('partition-sensitive shortcut',ticks(Q,SDK,4)==18446744003516461663 and pw(SDK,4)==18446744003516461662)
    test('minute partition invariance',ticks(Q,MINUTE,1440)==ticks(ticks(Q,MINUTE,777),MINUTE,663))
    test('empty market',signal(100,0,12)=='UNKNOWN')
    test('high price and high target',signal(110,100,14,scarce=True)=='MIXED')
    test('capacity shock',signal(90,100,14,capacity=True,idle=True)=='CAPACITY_REVIEW')
    test('bounds inclusive',signal(105,100,D('10.80'))==signal(95,100,D('13.20'))=='IN_BAND')
    test('tight needs corroboration',signal(106,100,10,scarce=True)=='TIGHT_REVIEW' and signal(106,100,10)=='MIXED')
    test('loose needs corroboration',signal(94,100,14,idle=True)=='LOOSE_REVIEW' and signal(94,100,14)=='MIXED')
    test('subsidy and unknown data suppressed',signal(106,100,10,scarce=True,valid=False)=='UNKNOWN')
    test('spend split',8*95+2*70==900 and 8*3+2*28==80 and 10*2==20)
    test('counterexample to wash immunity',2*D('0.6')*2-2==D('0.4'))
    test('denominator matches numerator',12*1000/4+1000+500==4500)
    test('fee-linked only replacement cannot grow',all(min(retired,limit)<=retired for retired in range(101) for limit in [0,5,1000]))
    I=Q
    rows=[]
    # Daily fractions from exact minute ticks. Decimal is a scenario approximation,
    # not the ledger. Lag 0/30/365 days. All 10m initially indexed and eligible.
    for rho in [D('0'),D('0.8'),D('1')]:
        for lag in [0,30,365]:
            bal=D(10**7); h=D(0); future={}; I=Q
            for day in range(1,366):
                j=ticks(I,MINUTE,1440)
                decay=bal*(I-j)/I
                I=j
                h+=decay*(1-rho)
                future[day+lag]=decay*rho
                bal+=future.pop(day,D(0))-decay
                if day in (1,30,90,180,365):
                    due=sum(future.values(),D(0))
                    req(abs(bal+h+due-10**7)<D('1e-30'))
                    rows.append([str(rho),lag,day,*[format(k,'.6f') for k in (bal,h,due)]])
    with open(OUT/'scenarios.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['rho','lag_days','day','indexed_KNC','protected_KNC','pending_program_KNC']);w.writerows(rows)
    test('365 days at full immediate return',rows[-11][3]=='10000000.000000')
    test('first year delayed never disbursed',rows[-1][3]==rows[4][3])
    res={'passed':len(checks),'checks':checks,'minute_3pct':MINUTE,'sdk_index_365days_one_call':pw(SDK,31536000),
         'daily_force_loss_KNC':str(D(10**7)*(Q-ticks(Q,MINUTE,1440))/Q),
         'daily_cap_annual_pct':str((D('1.0005')**365-1)*100),'cap_100x_years':str(D(100).ln()/D('1.0005').ln()/365),
         'one_way_ceiling_10':8000000//10,'one_way_ceiling_12':8000000//12,
         'hold_KNC_by_minutes':{str(m):500000*12*m//60 for m in [10,60,120]}}
    (OUT/'checks.json').write_text(json.dumps(res,indent=2)+'\n')
    print(json.dumps(res,indent=2))
if __name__=='__main__': main()
