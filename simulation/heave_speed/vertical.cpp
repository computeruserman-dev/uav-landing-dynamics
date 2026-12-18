// H038. Symmetric four-foot solution. z is aircraft height minus unloaded leg height.
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <vector>

struct State {
    double z, v, s, u;
    State add(State a, double h) const {
        return {z+h*a.z,v+h*a.v,s+h*a.s,u+h*a.u};
    }
};
struct Point {
    State y;
    double gap, rate, load, energy, power;
};
struct Model {
    double m,g,k,alpha,mp,K,C,leg,up,down,w,U,phase;
    int passive;
    State rhs(State a, double b, double db) const {
        const double gap=a.z-b+a.s, rate=a.v-db+a.u;
        const double F=k*std::max(0.,-gap)*std::max(0.,1-alpha*rate);
        return {a.v,F/m-g,a.u,passive ? (F-K*a.s-C*a.u)/mp-w*w*b : 0.};
    }
    Point eval(double t, State a) const {
        const double b=U/w*std::cos(w*t+phase), db=-U*std::sin(w*t+phase);
        const double gap=a.z-b+a.s, rate=a.v-db+a.u, d=std::max(0.,-gap);
        const double F=k*d*std::max(0.,1-alpha*rate);
        const double energy=(m*a.v*a.v+mp*a.u*a.u+K*a.s*a.s+k*d*d)/2+m*g*a.z;
        const double power=-mp*w*w*b*a.u-C*a.u*a.u+F*db+(F-k*d)*rate;
        return {a,gap,rate,F,energy,power};
    }
    Point step(Point a,double t,double h,int depth) const {
        const double angle=w*t+phase, mid=w*(t+h/2)+phase, end=w*(t+h)+phase;
        const double b=U/w*std::cos(mid), db=-U*std::sin(mid);
        const State y=a.y;
        auto f=rhs(y,U/w*std::cos(angle),-U*std::sin(angle));
        auto j=rhs(y.add(f,h/2),b,db);
        auto l=rhs(y.add(j,h/2),b,db);
        auto r=rhs(y.add(l,h),U/w*std::cos(end),-U*std::sin(end));
        auto q=eval(t+h,y.add(f,h/6).add(j,h/3).add(l,h/3).add(r,h/6));
        if (depth && ((a.gap<0)!=(q.gap<0))) {
            auto half=step(a,t,h/2,depth-1);
            return step(half,t+h/2,h/2,depth-1);
        }
        return q;
    }
    double clearance(Point a) const {
        return std::min({leg+a.gap,up+a.y.s,down-a.y.s});
    }
    // Replay a fraction of an interval to locate a stop, gap root or extremum.
    template<class F> double root(Point a,double t,double h,int depth,F value) const {
        double lo=0,hi=h;
        const bool left=value(a)>0;
        for(int i=0;i<36;i++) {
            double mid=(lo+hi)/2;
            if ((value(step(a,t,mid,depth))>0)==left) lo=mid;
            else hi=mid;
        }
        return (lo+hi)/2;
    }
};

int main(){
    Model p;
    double tc,dt,opening;
    int n,cycles,depth;
    State init;
    if (!(std::cin>>p.m>>p.g>>p.k>>p.alpha>>p.mp>>p.K>>p.C>>p.leg>>p.up>>p.down
          >>p.w>>p.U>>p.phase>>p.passive>>tc>>dt>>n>>cycles>>depth>>opening
          >>init.z>>init.v>>init.s>>init.u)) return 2;
    auto a=p.eval(tc,init);
    const double E0=a.energy;
    std::vector<State> ring(n);
    ring[0]=a.y;
    std::vector<double> events;
    double work=0,err=0,dq=0,dv=0,tail=-1e9,gear=0,smin=init.s,smax=init.s;
    double reaction=p.mp*p.g+p.K*init.s+p.C*init.u;
    double peak=0,tp=0,first=0,tf=0,cycle=0,cycleTime=0,later=0,ts=0,elapsed=0,flightGap=0;
    bool active=true,uncertain=false,cycleEnd=false;
    int episode=1,topEpisode=1,stop=0;
    for(int i=1;i<=cycles*n;i++){
        const double t0=(i-1)*dt,t=tc+t0;
        double h=dt;
        auto q=p.step(a,t,h,depth);
        // Resolve candidate interior extrema even with same-side endpoints.
        if(a.rate*q.rate<0){
            double r=p.root(a,t,h,depth,[](Point v){return v.rate;});
            auto e=p.step(a,t,r,depth);
            if(a.gap*q.gap>0 && (e.gap*q.gap<=0 || std::abs(e.gap)<opening)) uncertain=true;
            if(e.gap<=-p.leg) h=r;
            if(!active) flightGap=std::max(flightGap,e.gap);
        }
        if(a.y.u*q.y.u<0){
            double r=p.root(a,t,dt,depth,[](Point v){return v.y.u;});
            auto e=p.step(a,t,r,depth);
            if(e.y.s>=p.down || e.y.s<=-p.up) h=std::min(r,h);
        }
        if(h<dt || p.clearance(q)<=0){
            h=p.root(a,t,h,depth,[&](Point v){return p.clearance(v);});
            q=p.step(a,t,h,depth);
            stop=q.gap<=-p.leg+1e-10 ? 1 : (q.y.s>0 ? 2 : 3);
            if(std::abs(p.clearance(q))>1e-10) return 3;
        }
        elapsed=t0+h;
        if((q.gap<0)!=active){
            double r=p.root(a,t,h,depth,[](Point v){return v.gap;});
            auto e=p.step(a,t,r,depth);
            if(std::abs(e.rate)<1e-7 || (active ? e.rate<0 : e.rate>0)) uncertain=true;
            if(!active){
                if(flightGap<=opening || t0+r-events.back()<=1e-8) uncertain=true;
                episode++;
            }
            events.push_back(t0+r);
            active=!active;
            flightGap=0;
        }
        if(!active) flightGap=std::max(flightGap,q.gap);
        if(q.gap<0 && q.load==0) uncertain=true;
        if(!std::isfinite(q.energy+q.power)) return 4;
        work+=h*(a.power+q.power)/2;
        err=std::max(err,std::abs(q.energy-E0-work));
        gear=std::max(gear,-q.gap);
        smin=std::min(smin,q.y.s);
        if(q.y.s>smax){smax=q.y.s;ts=elapsed;}
        reaction=std::min(reaction,p.mp*p.g+p.K*q.y.s+p.C*q.y.u);
        if(q.load>peak){peak=q.load;tp=elapsed;topEpisode=episode;}
        if(events.empty() && a.rate>0 && q.rate<=0) cycleEnd=true;
        if(events.empty() && !cycleEnd && q.load>cycle){cycle=q.load;cycleTime=elapsed;}
        if(events.empty() && q.load>first){first=q.load;tf=elapsed;}
        if(episode>1) later=std::max(later,q.load);
        if(i>=(cycles-3)*n) tail=std::max(tail,q.gap);
        if(i>=(cycles-2)*n){
            auto old=ring[i%n];
            dq=std::max({dq,std::abs(old.z-q.y.z),std::abs(old.s-q.y.s)});
            dv=std::max({dv,std::abs(old.v-q.y.v),std::abs(old.u-q.y.u)});
        }
        ring[i%n]=q.y;
        a=q;
        if(stop) break;
    }
    if(events.empty()){first=cycle;tf=cycleTime;}
    std::cout<<std::setprecision(16)<<stop<<' '<<uncertain<<' '<<elapsed<<' '<<err<<' '
             <<dq<<' '<<dv<<' '<<tail<<' '<<first<<' '<<tf<<' '<<cycle<<' '<<peak<<' '<<tp<<' '
             <<topEpisode<<' '<<later<<' '<<gear<<' '<<smin<<' '<<smax<<' '<<ts<<' '
             <<reaction<<' '<<a.y.s<<' '<<a.y.u<<' '<<a.load;
    for(double t:events) std::cout<<' '<<t;
    std::cout<<'\n';
}
