import json,sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
n=[0]
def cmp(x,y,p):
    if n[0]>25: return
    if type(x)!=type(y): n[0]+=1; print(p,'TYPE',repr(x)[:200],repr(y)[:200]); return
    if isinstance(x,dict):
        if list(x)!=list(y):
            sx,sy=set(x),set(y); print(p,'KEYS -',list(sx-sy)[:10],'+',list(sy-sx)[:10], 'orderdiff' if sx==sy else ''); n[0]+=1
        for k in x:
            if k in y: cmp(x[k],y[k],p+'/'+str(k))
    elif isinstance(x,list):
        if len(x)!=len(y): n[0]+=1; print(p,'LEN',len(x),len(y))
        for i,(u,v) in enumerate(zip(x,y)): cmp(u,v,p+'[%d]'%i)
    elif x!=y: n[0]+=1; print(p,repr(x)[:200],'!=',repr(y)[:200])
cmp(a,b,'')
print('IDENTICAL' if a==b and json.dumps(a,ensure_ascii=False)==json.dumps(b,ensure_ascii=False) else 'DIFF')
