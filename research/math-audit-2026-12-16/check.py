from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(root))

from math import comb, log,sqrt
from das_vital.hdc_associative_cortex import (HDC_BITS, deterministic_hypervector as hv,
    hdc_encode_sequence as encode, hdc_bind as bind, hdc_hamming_distance as hd)
a,b,c=map(hv,"abc")
assert hd(bind(a,b),bind(a,c))==hd(b,c)
for n in (16, HDC_BITS+2):
    x=[a]*n
    x[1],x[-1]=b,c
    y=x.copy()
    y[1],y[-1]=x[-1],x[1]
    d=hd(encode(x),encode(y))
    print(n,"distance",d)
    assert (d==0)==(n==HDC_BITS+2)
for m in (1,3,9,31,101,501):
    k=m//2
    mu=comb(2*k,k)/4**k
    tau=sqrt(2*log(8192/.01)/HDC_BITS)
    print("items, iid signal, 1% null threshold",m,mu,tau)

# Reconstruct the deterministic 111-slot test with its original candidate pool.
import numpy as np
from das_vital.hdc_associative_cortex import KanervaAssociativeCortex, _POPLUT8
def byte_matrix(words):
    return np.stack(words).view(np.uint8)
ctx=KanervaAssociativeCortex()
noise=byte_matrix([ctx.symbol_hv(f"VAL::dist_val_{i}") for i in range(100)])
failures=ties=0
for trial in range(40):
    roles=[f"r_{trial}_{i}" for i in range(111)]
    values=[f"v_{trial}_{i}" for i in range(111)]
    record=ctx.encode_record(dict(zip(roles,values)))
    probes=byte_matrix([bind(record,ctx.symbol_hv("ROLE::"+r)) for r in roles])
    choices=np.concatenate((byte_matrix([ctx.symbol_hv("VAL::"+v) for v in values]),noise))
    for j in range(0,111,10):
        dist=_POPLUT8[probes[j:j+10,None,:]^choices[None,:,:]].sum(axis=2)
        failures+=int((dist.argmin(axis=1)!=np.arange(j,j+len(dist))).sum())
        ties+=int(((dist==dist.min(axis=1,keepdims=True)).sum(axis=1)>1).sum())
print("111 slots, 211 candidates, 4440 queries; errors/tied nearest",failures,ties)
assert failures==0
