// Independent transient replay. x is signed compression and q is its derivative.
// Use relative coordinates with zero elapsed time at touchdown. No H038 code.
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

struct State {
    double x, q, s, u;
    State plus(const State& d, double h) const {
        return {x+h*d.x, q+h*d.q, s+h*d.s, u+h*d.u};
    }
};
struct Replay {
    double m, mp, g, k, alpha, K, c, U, w, angle, step, until, trace_s;
    double force(const State& y) const {
        return k*std::max(y.x,0.)*std::max(1.+alpha*y.q,0.);
    }
    double drive(const State& y, double t) const {
        return K ? (K*y.s+c*y.u)/mp : -U*w*std::cos(angle+w*t);
    }
    State rhs(const State& y, double t) const {
        const double load = force(y), base = -U*w*std::cos(angle+w*t);
        const double stroke = K ? base+load/mp-drive(y,t) : 0.;
        return {y.q, g+base-stroke-load/m, y.u, stroke};
    }
    State next(const State& y, double t) const {
        State a=rhs(y,t), b=rhs(y.plus(a,step/2),t+step/2);
        State d=rhs(y.plus(b,step/2),t+step/2), e=rhs(y.plus(d,step),t+step);
        return y.plus(a,step/6).plus(b,step/3).plus(d,step/3).plus(e,step/6);
    }
    void solve(const std::string& id, State y) const {
        double crest=-1, x1=0, a1=0, valley=-1, x2=0, a2=0, padUp=-1;
        double peak=0, tp=0, pv=0, qv=0, cycle=0, second=0, end=-1;
        std::vector<double> switches;
        int episode=1, peakEpisode=1;
        const int n=std::lround(until/step);
        for(int i=0; i<=n; ++i){
            const double t=i*step, F=force(y), pad=-U*std::sin(angle+w*t)-y.u;
            if(F>peak){peak=F; tp=t; pv=pad; qv=y.q; peakEpisode=episode;}
            if(switches.empty()){
                if(valley<0) cycle=std::max(cycle,F);
                else if(end<0) second=std::max(second,F);
            }
            if(trace_s>0 && i<=std::lround(trace_s/step) && i%4==0){
                std::cout<<"T "<<id<<' '<<t<<' '<<F<<' '<<y.x<<' '<<y.q<<' '
                         <<pad<<' '<<pad-y.q<<' '<<y.s<<' '<<y.u<<' '<<rhs(y,t).q<<'\n';
            }
            if(i==n) break;
            State b=next(y,t);
            const double padNext=-U*std::sin(angle+w*(t+step))-b.u;
            if(padUp<0 && pad<0 && padNext>=0) padUp=t+step*pad/(pad-padNext);
            if(i>0 && (y.x>0)!=(b.x>0)){
                switches.push_back(t+step*y.x/(y.x-b.x));
                if(b.x>0) ++episode;
            }
            if(switches.empty() && (y.q>0)!=(b.q>0)){
                const double f=y.q/(y.q-b.q), when=t+step*f;
                State z{y.x+f*(b.x-y.x),0.,y.s+f*(b.s-y.s),y.u+f*(b.u-y.u)};
                if(crest<0){
                    crest=when; x1=z.x; a1=g+drive(z,when);
                } else if(valley<0){
                    valley=when; x2=z.x; a2=rhs(z,when).q;
                } else if(end<0) end=when;
            }
            y=b;
        }
        std::cout<<"R "<<id<<' '<<cycle<<' '<<peak<<' '<<tp<<' '<<peakEpisode<<' '
                 <<crest<<' '<<x1<<' '<<a1<<' '<<valley<<' '<<x2<<' '<<a2<<' '
                 <<end<<' '<<second<<' '<<pv<<' '<<pv-qv<<' '<<qv<<' '<<padUp;
        for(double time:switches) std::cout<<' '<<time;
        std::cout<<'\n';
    }
};

int main(){
    Replay r;
    State y;
    std::string id;
    std::cout<<std::setprecision(16);
    while(std::cin>>id>>r.m>>r.mp>>r.g>>r.k>>r.alpha>>r.K>>r.c>>r.U>>r.w>>r.angle
                  >>r.step>>r.until>>r.trace_s>>y.x>>y.q>>y.s>>y.u) r.solve(id,y);
    return std::cin.eof()?0:1;
}
