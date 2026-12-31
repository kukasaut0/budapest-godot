import sys
from PIL import Image; import numpy as np
t,out,*V=sys.argv[1:]; S=Image.new('RGB',(1600,450*len(V)))
for r,v in enumerate(V):
    I=[Image.open(f'shots/ab/{v}_{t}_{x}.jpg').convert('RGB') for x in 'AB']; a,b=[np.array(i).astype(int) for i in I]; print(v,'mean change',(b-a).mean().round(2),'over 12: %.1f %%'%(100*(abs(a-b).max(2)>12).mean()))
    for c,i in enumerate(I): S.paste(i.resize((800,450)),(c*800,r*450))
S.save(out)
