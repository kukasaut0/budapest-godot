# Makes tools/budapest/rides.json: the longest run of joined pieces of a street, 1.8 m right of its middle (for ride_test.gd). Run from the project folder.
import json,math
R=json.load(open('data/roads.json')); R=R if isinstance(R,list) else R['roads']
def run(n):
    ps=[[tuple(r['p'][i:i+2]) for i in range(0,len(r['p']),2)] for r in R if r.get('n')==n and r['k'] in('main','minor')]
    L=lambda p:sum(math.dist(a,b) for a,b in zip(p,p[1:]))
    best=[]
    for s in range(len(ps)):
        c=ps[s][:]; used={s}
        for rev in (0,1):
            while True:
                e=c[-1]; d=(c[-1][0]-c[-2][0],c[-1][1]-c[-2][1]); o=None
                for i,p in enumerate(ps):
                    if i in used: continue
                    for q in (p,p[::-1]):
                        if math.dist(q[0],e)<2:
                            v=(q[1][0]-q[0][0],q[1][1]-q[0][1]); k=(v[0]*d[0]+v[1]*d[1])/(math.hypot(*v)*math.hypot(*d)+1e-9)
                            if k>.5 and (o is None or k>o[0]): o=(k,i,q)
                if not o: break
                used.add(o[1]); c+=o[2][1:]
            c=c[::-1]
        if L(c)>L(best): best=c
    out=[]; 
    for i,p in enumerate(best):
        a,b=best[max(i-1,0)],best[min(i+1,len(best)-1)]; l=math.hypot(b[0]-a[0],b[1]-a[1]) or 1
        out+= [round(p[0]-(b[1]-a[1])/l*1.8,1),round(p[1]+(b[0]-a[0])/l*1.8,1)]
    print(n,len(ps),'pieces, run',round(L(best)),'m',out[:2],out[-2:]); return out
O={n:run(n) for n in ('Andrássy út','Kazinczy utca','Istenhegyi út','Rákóczi út','Költő utca','Szilágyi Erzsébet fasor','Jane Haining rakpart')}
json.dump(O,open('tools/budapest/rides.json','w'),ensure_ascii=False)
