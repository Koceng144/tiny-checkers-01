# Tiny checkers engine: 32-square bitboards, negamax + PVS + transposition
# table + capture quiescence, fixed node budget (deterministic: no clock,
# no unseeded randomness). Talks to the env at MAKEFUN_ENV_URL.
import json,os,sys,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
D=0xAA55AA55AA55AA55
F="abcdefgh"
I32=[-1]*64
for i in range(32):
    r=i>>2;f=(i&3)*2+(r&1);I32[r*8+f]=i
MP=[0,0,0,0,2,2,2,2,4,5,5,4,6,8,8,6,8,10,10,8,10,12,12,10,12,14,14,12,0,0,0,0]
KP=[0,1,1,0,1,2,2,1,2,4,4,2,3,6,6,3,3,6,6,3,2,4,4,2,1,2,2,1,0,1,1,0]
T={};HI={};KL={}
N=[0];LIM=20000;MATE=100000
class Cut(Exception): pass
def parse(p):
    a=p.split();B=W=K=0
    for i,c in enumerate(a[0]):
        r=i>>2;f=(i&3)*2+(r&1);b=r*8+f
        if c=='b':B|=1<<b
        elif c=='B':B|=1<<b;K|=1<<b
        elif c=='w':W|=1<<b
        elif c=='W':W|=1<<b;K|=1<<b
    return B,W,K,0 if a[1]=='b' else 1
def mstr(p):return ''.join(F[b&7]+str((b>>3)+1) for b in p)
def gen(B,W,K,sd,ply=0):
    P=B if sd==0 else W;O=W if sd==0 else B
    emp=~(B|W)&D;out=[];kl=KL.get(ply,())
    def sc(path,cap,cr):
        return -((cap.bit_count()<<10)+(cr<<8)+(0 if path in kl else 64)+min(HI.get((sd,path[0],path[-1]),0),1023)//64)
    def dfs(s,b,w,k,path,cap):
        r=s>>3;f=s&7;king=(k>>s)&1
        ds=((1,-1),(1,1),(-1,-1),(-1,1)) if king else ((1,-1),(1,1)) if sd==0 else ((-1,-1),(-1,1))
        found=False
        for dr,df in ds:
            nr=r+dr;nf=f+df;lr=r+2*dr;lf=f+2*df
            if 0<=nr<8 and 0<=nf<8 and 0<=lr<8 and 0<=lf<8:
                a=nr*8+nf;l=lr*8+lf
                o=w if sd==0 else b
                if (o>>a)&1 and not ((b|w)>>l)&1:
                    found=True
                    if sd==0:
                        b2=(b&~(1<<s))|(1<<l);w2=w&~(1<<a)
                    else:
                        w2=(w&~(1<<s))|(1<<l);b2=b&~(1<<a)
                    k2=(k&~(1<<s)&~(1<<a))|((1<<l) if king else 0)
                    if not king and lr==(7 if sd==0 else 0):
                        p2=path+(l,);out.append((p2,cap|(1<<a),1,b2,w2,k2,sc(p2,cap|(1<<a),1)))
                    elif not dfs(l,b2,w2,k2,path+(l,),cap|(1<<a)):
                        p2=path+(l,);out.append((p2,cap|(1<<a),0,b2,w2,k2,sc(p2,cap|(1<<a),0)))
        return found
    p=P
    while p:
        lb=p&-p;s=lb.bit_length()-1;p^=lb
        dfs(s,B,W,K,(s,),0)
    if out:return out
    # steps, shift-based: destinations first, then the piece that steps there
    mn=P&~K;kg=P&K
    if sd==0:
        d=(((mn<<7)&~0x8080808080808080)|((mn<<9)&~0x0101010101010101)|((kg<<7)&~0x8080808080808080)|((kg<<9)&~0x0101010101010101)|((kg>>7)&~0x0101010101010101)|((kg>>9)&~0x8080808080808080))&emp
        srcs=(-7,-9,7,9)
    else:
        d=(((mn>>7)&~0x0101010101010101)|((mn>>9)&~0x8080808080808080)|((kg<<7)&~0x8080808080808080)|((kg<<9)&~0x0101010101010101)|((kg>>7)&~0x0101010101010101)|((kg>>9)&~0x8080808080808080))&emp
        srcs=(7,9,-7,-9)
    while d:
        lb=d&-d;t=lb.bit_length()-1;d^=lb
        for ds_ in srcs:
            s=t+ds_
            if 0<=s<64 and (P>>s)&1:
                # a man may only step forward; a king any way
                if not (K>>s)&1:
                    if sd==0 and ds_>0:continue
                    if sd==1 and ds_<0:continue
                if sd==0:b2=(B&~(1<<s))|(1<<t);w2=W
                else:w2=(W&~(1<<s))|(1<<t);b2=B
                k2=(K&~(1<<s))|((1<<t) if (K>>s)&1 else 0)
                cr=1 if not (K>>s)&1 and t>>3==(7 if sd==0 else 0) else 0
                out.append(((s,t),0,cr,b2,w2,k2,sc((s,t),0,cr)))
    return out
def ev(B,W,K,sd):
    s=0;b=B&~K;pc=(B|W).bit_count()
    while b:
        lb=b&-b;i=lb.bit_length()-1;b^=lb
        s+=100+MP[I32[i]]
    b=B&K
    while b:
        lb=b&-b;i=lb.bit_length()-1;b^=lb
        s+=225+KP[I32[i]]
    w=W&~K
    while w:
        lb=w&-w;i=lb.bit_length()-1;w^=lb
        s-=100+MP[31-I32[i]]
    w=W&K
    while w:
        lb=w&-w;i=lb.bit_length()-1;w^=lb
        s-=225+KP[31-I32[i]]
    s+=s*(24-pc)//48
    return s if sd==0 else -s
def qs(B,W,K,sd,al,be,ply):
    N[0]+=1
    if N[0]>LIM:raise Cut
    st=ev(B,W,K,sd)
    if st>=be:return be
    if st>al:al=st
    if ply>24:return al
    ms=gen(B,W,K,sd,ply)
    if not ms:return -MATE+ply
    if not ms[0][1]:return al
    for m in ms:
        s=-qs(m[3],m[4],m[5],1-sd,-be,-al,ply+1)
        if s>=be:return be
        if s>al:al=s
    return al
def sr(B,W,K,sd,dep,al,be,ply):
    N[0]+=1
    if N[0]>LIM:raise Cut
    key=(B,W,K,sd);e=T.get(key) if dep>=2 else None
    if e and e[0]>=dep:
        if e[1]==0:return e[2]
        if e[1]==1 and e[2]>al:al=e[2]
        elif e[1]==2 and e[2]<be:be=e[2]
        if al>=be:return e[2]
    if dep<=0:return qs(B,W,K,sd,al,be,ply)
    ms=gen(B,W,K,sd,ply)
    if not ms:return -MATE+ply
    ao=al;bm=e[3] if e else None
    ms.sort(key=lambda m:(0 if bm and m[0]==bm else 1,m[6]))
    best=-10**9;bestm=None;fl=2
    for i,m in enumerate(ms):
        if i==0:s=-sr(m[3],m[4],m[5],1-sd,dep-1,-be,-al,ply+1)
        else:
            if i>=3 and dep>=3 and not m[1]:
                s=-sr(m[3],m[4],m[5],1-sd,dep-2,-al-1,-al,ply+1)
                if s>al:s=-sr(m[3],m[4],m[5],1-sd,dep-1,-al-1,-al,ply+1)
            else:
                s=-sr(m[3],m[4],m[5],1-sd,dep-1,-al-1,-al,ply+1)
            if al<s<be:s=-sr(m[3],m[4],m[5],1-sd,dep-1,-be,-al,ply+1)
        if s>best:
            best=s;bestm=m[0]
            if s>al:
                al=s
                if al>=be:
                    fl=1
                    if not m[1]:
                        KL[ply]=[m[0]]+KL.get(ply,[])[:1]
                        HI[(sd,m[0][0],m[0][-1])]=HI.get((sd,m[0][0],m[0][-1]),0)+dep*dep
                    break
    if best<=ao:fl=2
    elif best>=be:fl=1
    else:fl=0
    if len(T)>300000:T.clear()
    if dep>=2:T[key]=(dep,fl,best,bestm)
    return best
def choose(pos,legal):
    B,W,K,sd=parse(pos)
    ms=gen(B,W,K,sd)
    if not ms:return legal[0]
    if len(ms)==1:return mstr(ms[0][0])
    by={mstr(m[0]):m for m in ms}
    rms=[by[x] for x in legal if x in by]
    if not rms:return legal[0]
    N[0]=0;best=rms[0];dep=1
    while dep<40:
        try:
            al=-10**9;bd=None
            for i,m in enumerate(rms):
                if i==0:s=-sr(m[3],m[4],m[5],1-sd,dep-1,-10**9,-al,0)
                else:
                    s=-sr(m[3],m[4],m[5],1-sd,dep-1,-al-1,-al,0)
                    if s>al:s=-sr(m[3],m[4],m[5],1-sd,dep-1,-10**9,-al,0)
                if s>al:al=s;bd=m
            if bd is not None:best=bd
            rms.sort(key=lambda m:-HI.get((sd,m[0][0],m[0][-1]),0))
            dep+=1
        except Cut:
            break
    return mstr(best[0])
def post(p,b):
    r=u.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
    with u.urlopen(r) as x:return json.load(x)
if __name__=="__main__":
    while True:
        g=post("/game",{})
        if g["status"]=="done":break
        while g["status"]=="your_move":
            g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
        print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
    print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
