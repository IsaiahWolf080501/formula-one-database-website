import json, sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
def key(L):
    d={}; 
    for x in L:
        k=x[0]; i=0
        while (k,i) in d: i+=1
        d[(k,i)]=x
    return d
A=key(a); B=key(b)
print('only orig',[k for k in A if k not in B][:20]); print('only mine',[k for k in B if k not in A][:20])
n=0
for k in A:
    if k in B and A[k]!=B[k]:
        n+=1
        if n<=int(sys.argv[3] if len(sys.argv)>3 else 15):
            ya={s[0]:s for s in A[k][2]}; yb={s[0]:s for s in B[k][2]}
            for y in sorted(set(ya)|set(yb)):
                if ya.get(y)!=yb.get(y): print(k,y,'\n  O',json.dumps(ya.get(y),ensure_ascii=False),'\n  M',json.dumps(yb.get(y),ensure_ascii=False))
            if A[k][:2]!=B[k][:2]: print(k, A[k][:2], B[k][:2])
print('ndiff',n, 'order same' if [x[0] for x in a]==[x[0] for x in b] else 'order differs')
