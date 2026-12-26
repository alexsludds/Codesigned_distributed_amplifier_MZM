import sys; sys.argv=sys.argv[:1]
from tapscan0 import *; D=asbuilt()
import numpy as np
for fm in (100e6,2e9):
    f,e,s,_,_=ac(D,fmax=fm,n=40); f2,e2,_,_,_=ac(D,fmax=5e9,n=5); print([(round(a/1e6,1),round(20*np.log10(abs(b/e2[1])),2)) for a,b in zip(f,e)][::3])
