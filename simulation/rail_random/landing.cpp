// E03. H032 full-state RK4 extended to prescribed modal motion and a thrust ramp.
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
using namespace std;
using Z=complex<double>;
using State=array<double,8>;

double input() {
    double x;
    if(scanf("%lf",&x)!=1 || !isfinite(x)) exit(2);
    return x;
}
struct Signal {
    double x=0, v=0, a=0;
    void add(Z z,double w){x+=z.real(); v-=w*z.imag(); a-=w*w*z.real();}
};
struct Motion { Signal b,p,s; };
struct Mode { double w; Z b,p,s,step; };

Signal interp(Signal l,Signal r,double f,double h){
    // Quintic Hermite interpolant with consistent first and second derivatives.
    double a=l.v*h,b=.5*l.a*h*h,D=r.x-l.x-a-b,V=r.v*h-a-2*b,A=r.a*h*h-2*b;
    double c=10*D-4*V+A/2,d=-15*D+7*V-A,e=6*D-3*V+A/2;
    return {l.x+f*(a+f*(b+f*(c+f*(d+f*e)))),
            (a+f*(2*b+f*(3*c+f*(4*d+f*5*e))))/h,
            (2*b+f*(6*c+f*(12*d+20*f*e)))/(h*h)};
}
struct Point{
    State u,rhs;
    Motion base;
    double gap[4],rate[4],load[4],force=0,energy=0,power=0,comp=0;
};
struct Landing {
    double m=input(),g=input(),a=input(),b=input(),h=input(),ix=input(),iy=input();
    double kg=input(),alpha=input(),mp=input(),k=input(),c=input();
    double leg=input(),up=input(),down=input();
    int depth=int(input());
    double descent=input(),phi=input(),theta=input(),ramp=input(),end=input(),dt=input(),H=input();
    bool trace=input()!=0;
    int count=int(input());
    double x[4]={a,-a,-a,a}, y[4]={b,b,-b,-b};
    vector<Mode> modes;
    vector<Motion> knots;
    double tc=0;
    State initial{};
    bool active[4]={};
    Motion exact(double t) const {
        Motion u;
        for(auto &v:modes){
            Z rot=polar(1.,v.w*t);
            u.b.add(rot*v.b,v.w); u.p.add(rot*v.p,v.w); u.s.add(rot*v.s,v.w);
        }
        return u;
    }
    const char* setup(){
        double amp=a*abs(theta)+b*abs(phi),bound=0,acc=0,stroke=0;
        for(int j=0;j<count;j++){
            double w=input();
            Z z{input(),input()}, p{input(),input()};
            Z s=k ? -mp*w*w*z/Z{k-mp*w*w,c*w} : Z{};
            double surf=abs(z-s)+a*abs(p);
            amp+=surf; bound+=surf*w; acc+=surf*w*w; stroke+=abs(s);
            modes.push_back({w,z,p,s,polar(1.,w*H)});
        }
        if(stroke>=min(up,down)) return "prelimit";
        const double span=amp/descent+1.e-6;
        if(bound>=descent) {
            // Certify unique approach locally over all possible zeros.
            for(double t=-span;t<span;t+=H){
                auto q=exact(t);
                if(descent+q.b.v-q.s.v-a*abs(q.p.v)-acc*H<=0) return "approach";
            }
        }
        double roots[4];
        for(int i=0;i<4;i++){
            double l=-span,r=span;
            for(int j=0;j<44;j++){
                double t=(l+r)/2;
                auto q=exact(t);
                double gap=-descent*t-q.b.x+q.s.x+x[i]*(theta-q.p.x)-y[i]*phi;
                if(gap>0) l=t; else r=t;
            }
            roots[i]=(l+r)/2;
        }
        tc=*min_element(roots,roots+4);
        for(int i=0;i<4;i++) active[i]=(roots[i]-tc<=1e-8);
        auto q=exact(tc);
        initial={h-descent*tc,phi,theta,q.s.x,-descent,0,0,q.s.v};
        knots.resize(int(ceil(end/H))+2);
        for(auto v:modes){
            Z z=polar(1.,v.w*tc);
            for(auto& u:knots){
                u.b.add(z*v.b,v.w); u.p.add(z*v.p,v.w); z*=v.step;
            }
        }
        return nullptr;
    }
    Point eval(double t,const State& u) const {
        double j=t/H; int i=int(j); double f=j-i;
        Point q{};
        q.u=u;
        auto& p=knots[i]; auto& r=knots[i+1];
        auto z=q.base.b=interp(p.b,r.b,f,H);
        auto th=q.base.p=interp(p.p,r.p,f,H);
        double T=ramp ? m*g*max(0.,1-t/ramp) : 0;
        double mx=0,my=0;
        q.energy=(m*u[4]*u[4]+ix*u[5]*u[5]+iy*u[6]*u[6]+mp*u[7]*u[7]+k*u[3]*u[3])/2+m*g*(u[0]-h);
        q.power=T*u[4]+mp*z.a*u[7]-c*u[7]*u[7];
        for(int j=0;j<4;j++){
            double gap=q.gap[j]=u[0]-h-z.x+u[3]+x[j]*(u[2]-th.x)-y[j]*u[1];
            double rate=q.rate[j]=u[4]-z.v+u[7]+x[j]*(u[6]-th.v)-y[j]*u[5];
            double n=q.load[j]=gap<0 ? -kg*gap*max(0.,1-alpha*rate) : 0;
            q.force+=n; mx-=y[j]*n; my+=x[j]*n;
            if(gap<0){
                q.comp-=gap;
                q.energy+=.5*kg*gap*gap;
                q.power+=n*(z.v+x[j]*th.v)+(n+kg*gap)*rate;
            }
        }
        q.rhs={u[4],u[5],u[6],u[7],(q.force+T)/m-g,mx/ix,my/iy,
               k ? (q.force-k*u[3]-c*u[7])/mp+z.a : 0.};
        return q;
    }
    Point step(const Point& p,double t,double d,int levels) const {
        if(t<ramp-1e-12 && t+d>ramp+1e-12){
            auto mid=step(p,t,ramp-t,levels);
            return step(mid,ramp,t+d-ramp,levels);
        }
        auto add=[&](const State& rhs,double s){
            State v;
            for(int i=0;i<8;i++) v[i]=p.u[i]+s*rhs[i];
            return v;
        };
        auto k1=p.rhs;
        auto k2=eval(t+d/2,add(k1,d/2)).rhs;
        auto k3=eval(t+d/2,add(k2,d/2)).rhs;
        auto k4=eval(t+d,add(k3,d)).rhs;
        State v;
        for(int i=0;i<8;i++) v[i]=p.u[i]+d*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6;
        auto q=eval(t+d,v);
        if(levels) for(int i=0;i<4;i++) if((p.gap[i]<0)!=(q.gap[i]<0)){
            auto mid=step(p,t,d/2,levels-1);
            return step(mid,t+d/2,d/2,levels-1);
        }
        return q;
    }
};
double cubic(double x,double y,double dx,double dy,double f){
    return x+f*(dx+f*(3*(y-x)-2*dx-dy+f*(2*(x-y)+dx+dy)));
}
struct Stable {
    double start=-1, result=-1;
    void test(double t,bool ok,double window){
        if(!ok) start=-1;
        else if(start<0) start=t;
        else if(t-start>=window-1e-12 && result<0) result=start;
    }
};
void print(double v){
    if(v==-1e90) printf(" NA");
    else printf(" %.16g",v);
}

int main(){
    Landing L;
    if(auto msg=L.setup()){printf("%s -\n",msg);return 0;}
    auto p=L.eval(0,L.initial);
    string feet;
    int engaged=0;
    double closing=0;
    for(int i=0;i<4;i++) if(L.active[i]){
        feet+=char('1'+i); engaged++; closing=max(closing,-p.rate[i]);
        printf("E %d 0\n",i+1);
    }
    auto base=p.base;
    constexpr double missing=-1e90;
    double e0=p.energy,work=0,error=0,dt=L.dt;
    double peak=0,tp=0,cycle=0,tcy=0,first=0,tf=0,single=0,foot=0,gear=0;
    double az=-1e10,absaz=0,roll=0,pitch=0,smin=1e10,smax=-1e10,Rmin=1e10,Rmax=-1e10;
    double compression[4]={},load[4]={};
    double release=missing,left=missing,stop=missing;
    bool open=false,unresolved=false,falling=false,ended=false;
    Stable stable,shorter,stricter;
    int returns=0;
    const char* status="complete";
    for(int j=0;j<=round(L.end/dt);j++){
        double t=j*dt;
        if(j){
            auto q=L.step(p,(j-1)*dt,dt,L.depth);
            if(!isfinite(q.energy+q.power)){status="numerical"; break;}
            vector<pair<double,int>> events;
            // A cubic clearance minimum can precede an observed endpoint stop.
            auto checkStop=[&](double x,double y,double a,double b,const char* label){
                double right=1;
                if(a<0 && b>0){
                    double l=0,r=1;
                    for(int iter=0;iter<26;iter++){
                        double f=(l+r)/2;
                        double rate=a+f*(2*(3*(y-x)-2*a-b)+f*3*(2*(x-y)+a+b));
                        if(rate<0) l=f; else r=f;
                    }
                    right=(l+r)/2;
                }
                if(cubic(x,y,a,b,right)>0) return;
                double l=0;
                for(int iter=0;iter<32;iter++){
                    double f=(l+right)/2;
                    if(cubic(x,y,a,b,f)>0) l=f; else right=f;
                }
                double when=t-dt+dt*right;
                if(stop==missing || when<stop){status=label;stop=when;}
            };
            checkStop(L.down-p.u[3],L.down-q.u[3],-p.u[7]*dt,-q.u[7]*dt,"down");
            checkStop(L.up+p.u[3],L.up+q.u[3],p.u[7]*dt,q.u[7]*dt,"up");
            for(int i=0;i<4;i++){
                double x=p.gap[i], y=q.gap[i],a=dt*p.rate[i],b=dt*q.rate[i];
                checkStop(L.leg+x,L.leg+y,a,b,"gear");
                auto value=[&](double f){return cubic(x,y,a,b,f);};
                if((y<0)!=L.active[i]){
                    double l=0,r=1;
                    for(int k=0;k<35;k++){
                        double f=(l+r)/2;
                        if((value(f)<0)==L.active[i]) l=f; else r=f;
                    }
                    events.push_back({t-dt+dt*(l+r)/2,(i+1)*(y<0 ? 1:-1)});
                    L.active[i]=y<0;
                } else if(j>1 && a*b<0){
                    double l=0,r=1;
                    for(int k=0;k<24;k++){
                        double f=(l+r)/2;
                        double rate=a+f*(2*(3*(y-x)-2*a-b)+f*3*(2*(x-y)+a+b));
                        if(rate*a>0) l=f; else r=f;
                    }
                    double valueAtTurn=value((l+r)/2);
                    if(valueAtTurn*y<=0 || abs(valueAtTurn)<1e-8 || valueAtTurn<=-L.leg)
                        unresolved=true;
                }
            }
            // Keep the trial endpoint only for root finding. Reconstruct the
            // physical state and rates at the earliest stop, before quadrature.
            double elapsed=dt;
            if(stop!=missing){
                elapsed=stop-(t-dt);
                const double f=elapsed/dt;
                State u;
                for(int i=0;i<4;i++){
                    double x=p.u[i],y=q.u[i],a=dt*p.u[i+4],b=dt*q.u[i+4];
                    u[i]=cubic(x,y,a,b,f);
                    u[i+4]=(a+f*(2*(3*(y-x)-2*a-b)+f*3*(2*(x-y)+a+b)))/dt;
                }
                t=stop;
                q=L.eval(t,u);
            }
            work+=elapsed*(p.power+q.power)/2;
            error=max(error,abs(q.energy-e0-work));
            sort(events.begin(),events.end());
            for(auto [when,sign]:events){
                if(stop!=missing && when>stop) break;
                printf("E %d %.16g\n",sign,when);
                if(sign>0 && !engaged){
                    if(!open || when-left<=1e-8) unresolved=true;
                    returns++; stable=shorter=stricter=Stable{};
                }
                engaged+=sign>0 ? 1:-1;
                if(!engaged){left=when; open=false;}
            }
            if(!engaged && *min_element(q.gap,q.gap+4)>1e-8){
                if(release==missing) release=left;
                open=true;
            }
            if(falling && q.comp>=p.comp) ended=true;
            if(q.comp<p.comp) falling=true;
            p=q;
        }
        if(L.trace && (t<=.4 || j%20==0 || stop!=missing))
            printf("T %.12g %.12g %.12g %.12g %.12g %.12g %.12g\n",
                   t,p.force,1000*p.u[3],p.base.b.x,p.base.p.x,p.base.b.v,p.base.b.a);
        if(p.force>peak){peak=p.force;tp=t;}
        if(release==missing && p.force>first){first=p.force;tf=t;}
        if(!ended && release==missing && p.force>cycle){cycle=p.force;tcy=t;}
        az=max(az,p.rhs[4]); absaz=max(absaz,abs(p.rhs[4]));
        roll=max(roll,abs(p.u[1]));pitch=max(pitch,abs(p.u[2]));
        smin=min(smin,p.u[3]);smax=max(smax,p.u[3]);
        double R=L.mp*L.g+L.k*p.u[3]+L.c*p.u[7];
        Rmin=min(Rmin,R); Rmax=max(Rmax,R);
        double speed=0;
        for(int i=0;i<4;i++){
            gear=max(gear,-p.gap[i]);
            compression[i]=max(compression[i],-1000*p.gap[i]);load[i]=max(load[i],p.load[i]);
            if(p.load[i]>single){single=p.load[i];foot=i+1;}
            speed=max(speed,abs(p.rate[i]));
        }
        stable.test(t,engaged==4 && speed<.02,.5);
        shorter.test(t,engaged==4 && speed<.02,.25);
        stricter.test(t,engaged==4 && speed<.01,.5);
        if(stop!=missing) break;
    }
    if(unresolved && stop==missing) status="numerical";
    printf("%s %s",status,feet.c_str());
    for(auto v:{stop,L.tc,closing,L.initial[3],L.initial[7],cycle,tcy,first,tf,release,
                peak,tp,single,foot,1000*gear,az,absaz,roll,pitch,double(returns),
                1000*smin,1000*smax,Rmin,Rmax,error/(.5*L.m*L.descent*L.descent)}) print(v);
    for(auto s:{stable,shorter,stricter})print(s.result<0 ? missing:s.result);
    for(double v:compression)print(v);
    for(double v:load)print(v);
    for(double v:{base.b.x,base.b.v,base.p.x,base.p.v})print(v);
    printf("\n");
}
