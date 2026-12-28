# Matrix helpers
import math
def mul(a,b): return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def tr(x,y,z): return [[1,0,0,x],[0,1,0,y],[0,0,1,z],[0,0,0,1]]
def rot(ax,d):
    c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); m=tr(0,0,0); u,v=(ax+1)%3,(ax+2)%3; m[u][u]=c;m[v][v]=c;m[v][u]=s;m[u][v]=-s; return m
def pt(m,p): return [sum(m[i][k]*p[k] for k in range(3))+m[i][3] for i in range(3)]
