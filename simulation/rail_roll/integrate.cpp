// H032. Full-window RK4 integration with two prescribed angular frequencies.
// Binary stdout contains transient samples followed by full-window checks.
// All physical constants, initial data and stopping limits come from Python.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>

using State = std::array<double,8>;
struct Node {
    State u, rhs;
    double gap[4], rate[4], load[4], force, energy, power, base, db;
};
static_assert(sizeof(Node)==33*sizeof(double),"unexpected padding");

void require(bool ok,const char *why) {
    if (!ok) { std::fprintf(stderr,"%s\n",why); std::exit(2); }
}
double input() {
    double v;
    require(std::scanf("%lf",&v)==1 && std::isfinite(v),"bad input");
    return v;
}
struct Model {
    double m=input(), g=input(), a=input(), b=input(), h=input(), ix=input(), iy=input();
    double kg=input(), alpha=input(), mp=input(), kp=input(), cp=input();
    bool passive=input()!=0;
    double w=input(), wr=input(), br=input(), bi=input(), tr=input(), ti=input(), fr=input(), fi=input();
    double leg=input(), up=input(), down=input();
    Node eval(double t,const State& u,bool detail=true) const {
        double co=std::cos(w*t),si=std::sin(w*t),cr=std::cos(wr*t),sr=std::sin(wr*t);
        double base=br*co-bi*si, db=-w*(br*si+bi*co);
        double theta=tr*co-ti*si, vt=-w*(tr*si+ti*co);
        double phi=fr*cr-fi*sr, vp=-wr*(fr*sr+fi*cr);
        double dz=u[0]-h-base+u[3],dv=u[4]-db+u[7];
        double force=0,mx=0,my=0;
        Node p{};
        if (detail) {
            p.u=u; p.base=base; p.db=db;
            p.energy=(m*u[4]*u[4]+ix*u[5]*u[5]+iy*u[6]*u[6]+mp*u[7]*u[7]+kp*u[3]*u[3])/2+m*g*(u[0]-h);
            p.power=-mp*w*w*base*u[7]-cp*u[7]*u[7];
        }
        for (int i=0;i<4;i++) {
            double x=(i==0 || i==3) ? a : -a, y=i<2 ? b : -b;
            double gap=dz+x*(u[2]-theta)-y*(u[1]-phi);
            double rate=dv+x*(u[6]-vt)-y*(u[5]-vp);
            double n=gap<0 ? -kg*gap*std::max(0.,1-alpha*rate) : 0;
            force+=n; mx-=y*n; my+=x*n;
            if (detail) {
                p.gap[i]=gap; p.rate[i]=rate; p.load[i]=n;
                if (gap<0) {
                    require(n>0,"force clamp active");
                    p.energy+=.5*kg*gap*gap;
                    p.power+=n*(db+x*vt-y*vp)+(n+kg*gap)*rate;
                }
            }
        }
        double acc=passive ? (force-kp*u[3]-cp*u[7])/mp-w*w*base : 0;
        p.rhs={u[4],u[5],u[6],u[7],force/m-g,mx/ix,my/iy,acc};
        p.force=force;
        return p;
    }
    Node step(const Node& p,double t,double dt,int levels) const {
        const State& u=p.u;
        auto add=[&](const State& k,double s){
            State v;
            for(int i=0;i<8;i++) v[i]=u[i]+s*k[i];
            return v;
        };
        const auto& k1=p.rhs;
        auto k2=eval(t+dt/2,add(k1,dt/2),false).rhs;
        auto k3=eval(t+dt/2,add(k2,dt/2),false).rhs;
        auto k4=eval(t+dt,add(k3,dt),false).rhs;
        State v;
        for(int i=0;i<8;i++) v[i]=u[i]+dt*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6;
        Node q=eval(t+dt,v);
        if (levels>0) for(int i=0;i<4;i++) {
            if ((p.gap[i]<0)!=(q.gap[i]<0)) {
                auto mid=step(p,t,dt/2,levels-1);
                return step(mid,t+dt/2,dt/2,levels-1);
            }
        }
        return q;
    }
};

int main(){
    Model m;
    double tc=input(),dt=input();
    int n=int(input()),periods=int(input()),keep=int(input()),depth=int(input());
    State u;
    for(double& x:u) x=input();
    require(n>keep && periods>=4,"period error");
    auto p=m.eval(tc,u);
    double e0=p.energy,work=0,err=0,strokeLow=0,strokeHigh=0,reaction=1e10,gear=0;
    double lateGap=-1.,lateForce=0.,lateLeg=0.,maxF=0.,maxLeg=0.,maxRate=0.;
    double dq[2]={},dv[2]={},maxGap=-1.,scale[]={1.,m.b,m.a,1.};
    std::vector<State> ring(n);
    int start=(periods-3)*n;
    for(int j=0;j<=n*periods;j++){
        if(j>0){
            auto q=m.step(p,tc+(j-1)*dt,dt,depth);
            work+=dt*(p.power+q.power)/2;
            p=q;
        }
        if(j<=keep) require(std::fwrite(&p,sizeof(Node),1,stdout)==1,"write error");
        err=std::max(err,std::abs(p.energy-e0-work));
        require(std::isfinite(p.energy+work),"nonfinite state");
        strokeLow=std::min(strokeLow,p.u[3]); strokeHigh=std::max(strokeHigh,p.u[3]);
        reaction=std::min(reaction,m.mp*m.g+m.kp*p.u[3]+m.cp*p.u[7]);
        maxF=std::max(maxF,p.force);
        require(strokeLow > -m.up && strokeHigh < m.down,"guide stop");
        if(j>=keep) lateForce=std::max(lateForce,p.force);
        for(int i=0;i<4;i++){
            require(p.gap[i]>-m.leg,"leg stop");
            gear=std::max(gear,-p.gap[i]);
            maxLeg=std::max(maxLeg,p.load[i]);
            if(j>=keep) {
                lateGap=std::max(lateGap,p.gap[i]);
                lateLeg=std::max(lateLeg,p.load[i]);
                maxRate=std::max(maxRate,std::abs(p.rate[i]));
            }
            if(j>=start) maxGap=std::max(maxGap,p.gap[i]);
        }
        if(j>=start+n){
            const auto& old=ring[j%n];
            for(int k=0;k<2;k++) if(j>=start+(k+1)*n && j<=start+(k+2)*n) {
                for(int i=0;i<4;i++){
                    dq[k]=std::max(dq[k],scale[i]*std::abs(p.u[i]-old[i]));
                    dv[k]=std::max(dv[k],scale[i]*std::abs(p.u[i+4]-old[i+4]));
                }
            }
        }
        ring[j%n]=p.u;
    }
    double summary[]={err,dq[0],dq[1],dv[0],dv[1],maxGap,lateGap,maxRate,lateForce,lateLeg,
                      maxF,maxLeg,gear,strokeLow,strokeHigh,reaction};
    require(std::fwrite(summary,sizeof(summary),1,stdout)==1,"summary write error");
}
