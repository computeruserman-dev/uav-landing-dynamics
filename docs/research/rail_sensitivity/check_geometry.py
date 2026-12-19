"""Finite difference of the foot gap and virtual-power balance for the rotated law."""
from random import Random
from math import sin, cos

if not __debug__:
    raise SystemExit('Enable assertions')
draw=Random(318).uniform
gap_error=power_error=0
for i in range(4096):
    x,y,h=draw(-.25,.25),draw(-.25,.25),draw(.1,.4)
    phi,theta,p=draw(-.45,.45),draw(-.45,.45),draw(-1e-3,1e-3)
    z,s,a=draw(-.01,.01),draw(-.01,.01),h+draw(-.03,.01)
    v,dp,w,dphi,dtheta,ds=[draw(-2,2) for _ in range(6)]

    def gap(t):
        P,T=phi+dphi*t,theta+dtheta*t
        U=y*sin(P)+h*cos(P)
        X=x*cos(T)+U*sin(T)
        Z=U*cos(T)-x*sin(T)
        return a+t*v-Z-(z+t*w)+(s+t*ds)-X*(p+t*dp)

    dt=2e-6
    rate=(gap(dt)-gap(-dt))/(2*dt)
    sp,cp,st,ct=sin(phi),cos(phi),sin(theta),cos(theta)
    U=y*sp+h*cp
    X,Z=x*ct+U*st,U*ct-x*st
    M,N=-(y*cp-h*sp)*(ct+p*st),X-p*Z
    test=v-w+ds+M*dphi+N*dtheta-X*dp
    gap_error=max(gap_error,abs(rate-test))
    if gap(0)<0:
        n=-2500*gap(0)*max(0.,1-test/3)
        power=n*(w+X*dp)+(n+2500*gap(0))*test
        independent=n*(v+ds+M*dphi+N*dtheta)+2500*gap(0)*rate
        power_error=max(power_error,abs(power-independent))
print('maximum gap rate error m/s',gap_error,'maximum contact power error W',power_error)
assert gap_error<1e-8 and power_error<1e-6
