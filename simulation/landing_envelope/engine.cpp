// R1. Full post-touchdown RK4 integration for the landing envelope.
// Initial roll and lateral input vanish. Mirror feet (1,4) and (2,3)
// have identical histories, so roll moments cancel identically. Integrate
// the invariant plane, retaining the two longitudinal moment arms.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {
using std::abs;
using std::min;
using std::max;
constexpr double g=9.81, mp=4.70, arm=.1191, Iy=.0354, tau=6.283185307179586;
struct Input {
    std::string id;
    double dt, duration;
    int mode;
    double m,k,alpha,K,C,w,br,bi,tr,ti,tc,V,s0,sd0,decay;
    int cosine;
    std::string trace;
    bool read(std::istream& in) {
        return bool(in >> id >> dt >> duration >> mode >> m >> k >> alpha >> K >> C >> w
                    >> br >> bi >> tr >> ti >> tc >> V >> s0 >> sd0 >> decay >> cosine >> trace);
    }
};
struct Motion {
    double b, v, th, rate, T;
};
struct State {
    double z,th,s,v,rate,sd;
};
struct Work {
    double thrust,base,leg,guide,actuator;
    double net() const { return thrust+base-leg-guide+actuator; }
};
struct Right {
    double az,ang,ds;
    Work power;
    double ff,fr,x,y,q,r;
    double force() const {return 2*(ff+fr);}
    int mask() const {return (x>0 ? 9:0)|(y>0 ? 6:0);}
    double mean() const {return 500*(max(x,0.)+max(y,0.));}
    double slope(int mask) const {return 500*((mask&9?q:0)+(mask&6?r:0));}
};
struct Point {
    double time;
    State u;
    Right f;
    Motion b;
};
double load(double k,double d,double q,double a) {
    return k*max(0.,d)*max(0.,1+a*q);
}
struct Model:Input {
    double inv,weight;
    explicit Model(const Input& d):Input(d),inv(1/m),weight(m*g) {}
    double thrust(double t) const {
        if(t>=decay) return 0;
        return weight*(cosine ? .5*(1+cos(.5*tau*t/decay)):1-t/decay);
    }
    Motion motion(double t) const {
        double a=w*(tc+t),si=sin(a),co=cos(a);
        return {br*co-bi*si,-w*(br*si+bi*co),tr*co-ti*si,-w*(tr*si+ti*co),thrust(t)};
    }
    Right eval(State u,Motion b) const {
        double d=b.b-u.z-u.s,e=arm*(b.th-u.th), v=b.v-u.v-u.sd, l=arm*(b.rate-u.rate);
        double x=d+e,y=d-e,q=v+l,r=v-l;
        double ff=load(k,x,q,alpha),fr=load(k,y,r,alpha);
        double F=2*(ff+fr), moment=(2*arm)*(ff-fr), acc=-w*w*b.b;
        // Mode 2 suppresses feedback using the force required to hold free motion.
        double drive=mode==2 ? -F:0;
        double ds=mode ? (F+drive-K*u.s-C*u.sd)/mp+acc:0;
        Work power{b.T*u.v, mp*acc*u.sd+F*b.v+moment*b.rate,
                   2*((ff-k*max(x,0.))*q+(fr-k*max(y,0.))*r),C*u.sd*u.sd,drive*u.sd};
        return {(F+b.T)*inv-g,moment/Iy,ds,power,ff,fr,x,y,q,r};
    }
    double leg_energy(const Right& f) const {
        return k*(max(0.,f.x)*f.x+max(0.,f.y)*f.y);
    }
    double energy(const Point& p) const {
        const auto& u=p.u;
        return leg_energy(p.f)+weight*u.z+.5*(m*u.v*u.v+Iy*u.rate*u.rate+mp*u.sd*u.sd+K*u.s*u.s);
    }
    double reaction(const Point& p) const {
        return mode ? mp*g+K*p.u.s+C*p.u.sd:mp*(g-w*w*p.b.b)+p.f.force();
    }
    // Reuse endpoint acceleration at the next step. RK weights apply to
    // instantaneous powers as well as the position and momentum equations.
    Point step(const Point& p,double t, Work& work) const {
        double h=t-p.time, a=h*.5, j=h/6;
        const State& u=p.u;
        auto add=[&](const State& v, const Right& f,double b)->State{
            return {u.z+b*v.v,u.th+b*v.rate,u.s+b*v.sd,u.v+b*f.az,u.rate+b*f.ang,u.sd+b*f.ds};
        };
        Motion mid=motion(p.time+a),end=motion(t);
        const auto& f=p.f;
        State l=add(u,f,a);
        Right fl=eval(l,mid);
        State r=add(l,fl,a);
        Right fr=eval(r,mid);
        State y=add(r,fr,h);
        Right fy=eval(y,end);
        auto inc=[&](double a1,double a2,double a3,double a4){return j*(a1+2*(a2+a3)+a4);};
        State q{u.z+inc(u.v,l.v,r.v,y.v),u.th+inc(u.rate,l.rate,r.rate,y.rate),
                u.s+inc(u.sd,l.sd,r.sd,y.sd),u.v+inc(f.az,fl.az,fr.az,fy.az),
                u.rate+inc(f.ang,fl.ang,fr.ang,fy.ang),u.sd+inc(f.ds,fl.ds,fr.ds,fy.ds)};
        auto sum=[&](double Work::*member){
            return inc(f.power.*member,fl.power.*member,fr.power.*member,fy.power.*member);
        };
        work={sum(&Work::thrust),sum(&Work::base),sum(&Work::leg),sum(&Work::guide),sum(&Work::actuator)};
        return {t,q,eval(q,end),end};
    }
};

// Store all compression turnarounds. A geometric release and a zero
// clamped force are distinct. Window ends truncate the final cycle.
struct Peak {
    double force=-1,time=0,stroke=0,node=-1;
    int mask=0;
    double ff=0,fr=0,x=0,y=0,q=0,r=0;
    void observe(const Point& p,bool sampled=true){
        const auto& f=p.f;
        if(sampled) node=max(node,f.force());
        if(f.force()>force){
            force=f.force(); time=p.time; stroke=p.u.s; mask=f.mask();
            ff=f.ff; fr=f.fr; x=f.x; y=f.y; q=f.q; r=f.r;
        }
    }
};
struct Event {double t; int old,now; double left,right,x,y,q,r;};
struct Cycle {
    int ep,no;
    double start,end;
    Peak peak;
    double crest=-1,tcrest=0,trough=0;
    int closed=0;
};
struct Episodes {
    std::vector<Event> events;
    std::vector<Cycle> cycles;
    Cycle cur{};
    int ep=0;
    bool falling=false,flight=false,uncertain=false;
    double open=0,release=-1;
    void begin(double t){
        cur={++ep,1,t,t,{}};
        falling=false; flight=false;
    }
    void close(double t,double depth,int why){
        cur.end=t;
        cur.trough=depth;
        cur.closed=why;
        cycles.push_back(cur);
        if(why==1) cur={ep,cur.no+1,t,t,{}};
        falling=false;
    }
    void change(const Point& p,int before,int after,double lo,double hi){
        const auto& f=p.f;
        events.push_back({p.time,before,after,lo,hi,f.x,f.y,f.q,f.r});
        if(!before){
            if(flight && (open<=1e-8 || p.time-cycles.back().end<=1e-8)) uncertain=true;
            begin(p.time);
        }
        if(!after){
            if(release<0) release=p.time;
            close(p.time,0,2); flight=true; open=0;
        }
        if(before && after && falling && f.slope(before)<0 && f.slope(after)>=0)
            close(p.time,f.mean(),1);
    }
    void turn(const Point& v,bool crest) {
        if(crest){
            cur.crest=v.f.mean(); cur.tcrest=v.time;
            falling=true;
        } else if(falling){
            close(v.time,v.f.mean(),1);
        }
    }
    int largest() const {
        int best=0;
        for(size_t j=1;j<cycles.size();++j)
            if(cycles[j].peak.force>cycles[best].peak.force) best=int(j);
        return best;
    }
    bool tied(int best) const {
        const double pk=cycles[best].peak.force;
        for(size_t j=0;j<cycles.size();++j)
            if(int(j)!=best && cycles[j].peak.force>=pk-max(1e-7,pk*1.e-6)) return true;
        return false;
    }
};
struct Tail {
    long period,start;
    bool stationary,contact=true;
    double pos[2]{},vel[2]{},peak=0;
    std::vector<State> buffer;
    State rest{};
    explicit Tail(const Model& m) {
        stationary=m.br==0 && m.bi==0 && m.tr==0 && m.ti==0;
        period=std::lround((stationary || m.w==0 ? .8:tau/m.w)/m.dt);
        start=std::lround(m.duration/m.dt)-3*period;
        if(stationary){
            rest.s=m.mode==1 ? m.weight/m.K:0;
            rest.z=-rest.s-m.weight/(4*m.k);
        } else if(start>=0) buffer.resize(period);
    }
    void observe(long i,const Point& p) {
        if(start<0){contact=false;return;}
        peak=max(peak,p.f.force());
        contact &= p.f.mask()==15;
        auto diff=[&](int j,const State& v){
            auto u=p.u;
            pos[j]=max({pos[j],abs(u.z-v.z),arm*abs(u.th-v.th),abs(u.s-v.s)});
            vel[j]=max({vel[j],abs(u.v-v.v),arm*abs(u.rate-v.rate),abs(u.sd-v.sd)});
        };
        long n=i-start;
        if(stationary) diff(n>=2*period,rest);
        else {
            auto& old=buffer[n%period];
            if(n>=period && n<=2*period) diff(0,old);
            if(n>=2*period) diff(1,old);
            old=p.u;
        }
    }
};

struct Totals {
    double smin=1e10,smax=-1e10,rmin=1e10,rmax=-1e10,foot=0,leg=0,pitch=0;
    double az=-1e10,azt=0,Taz=0;
    bool clamped=false;
    void sample(const Model& m,const Point& p) {
        double s=p.u.s,R=m.reaction(p);
        smin=min(smin,s); smax=max(smax,s);
        rmin=min(rmin,R); rmax=max(rmax,R);
        auto& f=p.f;
        foot=max({foot,f.ff,f.fr}); leg=max({leg,f.x,f.y});
        pitch=max(pitch,2*arm*abs(f.ff-f.fr));
        if(f.az>az){az=f.az; azt=p.time; Taz=p.b.T;}
        if((f.x>0 && 1+m.alpha*f.q<=0)||(f.y>0 && 1+m.alpha*f.r<=0)) clamped=true;
    }
};
struct History {
    std::string path;
    FILE* fp=nullptr;
    struct Row {double time; State u; Work w;};
    std::vector<Row> pending;
    explicit History(std::string dest):path(dest){
        if(path=="-") return;
        fp=fopen(path.c_str()+(path[0]=='+'),"wx");
        if(!fp){perror("trace");exit(2);}
        fputs("t_s,F_N,d_mm,mask,T_N,v_m_s,pad_v_m_s,s_mm,R_N,g1,g2,q1,q2,N1,N2,az,theta,theta_rate,leg_J,spring_J,energy_J,thrust_J,base_J,leg_loss_J,guide_loss_J,actuator_J\n",fp);
    }
    void write(const Model& m,const Point& p,const Work& w) {
        auto& f=p.f;
        fprintf(fp,"%.14g,%.14g,%.14g,%d,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g,%.14g\n",
                p.time,f.force(),f.mean(),f.mask(),p.b.T,p.u.v,p.b.v-p.u.sd,
                p.u.s*1000,m.reaction(p),-f.x,-f.y,f.q,f.r,f.ff,f.fr,f.az,p.u.th,p.u.rate,
                m.leg_energy(f),.5*m.K*p.u.s*p.u.s,m.energy(p),w.thrust,w.base,w.leg,w.guide,w.actuator);
    }
    void save(const Model& m,const Point& p,const Work& w) {
        if(path[0]=='+' && p.time>.35) {
            if(pending.empty()) pending.reserve(size_t(m.duration/m.dt)+2048);
            pending.push_back({p.time,p.u,w});
        }
        else write(m,p,w);
    }
    void finish(const Model& m,const Episodes& e,double end,double azt) {
        if(!fp) return;
        std::vector<double> times{end,azt};
        for(auto& u:e.events) times.push_back(u.t);
        for(auto& c:e.cycles) {
            times.push_back(c.peak.time); times.push_back(c.tcrest); times.push_back(c.end);
        }
        std::sort(times.begin(),times.end());
        size_t j=0;
        for(auto& row:pending){
            while(j<times.size() && times[j]<row.time-3*m.dt) ++j;
            if(j<times.size() && times[j]<=row.time+3*m.dt) {
                auto b=m.motion(row.time);
                write(m,{row.time,row.u,m.eval(row.u,b),b},row.w);
            }
        }
        if(fclose(fp)) exit(2);
    }
};
struct Audit {
    double first=0, residual=0, gross=0;
    Work sum{};
    void update(const Model& m,const Point& p,Work w){
        sum.thrust+=w.thrust; sum.base+=w.base; sum.leg+=w.leg;
        sum.guide+=w.guide; sum.actuator+=w.actuator;
        gross+=abs(w.thrust)+abs(w.base)+abs(w.actuator);
        residual=max(residual,abs((m.energy(p)-first)-sum.net()));
    }
};
const char* stopped(const Point& p) {
    if(max(p.f.x,p.f.y)>=.03) return "leg";
    if(p.u.s>=.03) return "down";
    if(p.u.s<=-.02) return "up";
    return nullptr;
}

struct Run {
    Model m;
    Tail tail;
    History trace;
    Totals bounds;
    Audit audit;
    Episodes e;
    const char *stop=nullptr;
    explicit Run(const Input& d):m(d),tail(m),trace(m.trace) {}

    // Detect touching a boundary and returning within a single step.
    // Split potential crossings and evaluate the interior turn itself.
    static bool risk(double x,double v,double y,double u,double h,double limit) {
        return v>0 && u<0 && max(x,y)+h*max(v,-u)>=limit;
    }
    static bool tip(double x,double v,double y,double u,double h) {
        if(x>0) return risk(-x,-v,-y,-u,h,-1e-8);
        return risk(x,v,y,u,h,-1e-8);
    }
    bool split(const Point& a,const Point& b) {
        auto& l=a.f; auto& r=b.f;
        if(l.mask()!=r.mask() || stopped(b)) return true;
        double h=b.time-a.time;
        if(tip(l.x,l.q,r.x,r.q,h)||tip(l.y,l.r,r.y,r.r,h)){
            if(h<1e-9) e.uncertain=true;
            return true;
        }
        return risk(l.x,l.q,r.x,r.q,h,.03)||risk(l.y,l.r,r.y,r.r,h,.03)
            ||risk(a.u.s,a.u.sd,b.u.s,b.u.sd,h,.03)
            ||risk(-a.u.s,-a.u.sd,-b.u.s,-b.u.sd,h,.02);
    }
    double force_rate(const Point& p) const {
        auto& f=p.f;
        double b=-m.w*m.w*p.b.b-f.az-f.ds,t=arm*(-m.w*m.w*p.b.th-f.ang);
        double d=f.ff>0 ? f.q*(1+m.alpha*f.q)+m.alpha*f.x*(b+t):0;
        double r=f.fr>0 ? f.r*(1+m.alpha*f.r)+m.alpha*f.y*(b-t):0;
        return 2*m.k*(d+r);
    }
    template<class F>
    Point root(const Point& a,const Point& b,F rate) const {
        double lo=a.time,hi=b.time;
        Work w;
        bool left=rate(a)>0;
        for(int i=0;i<18;++i){
            auto mid=m.step(a,(lo+hi)*.5,w);
            if((rate(mid)>0)==left) lo=mid.time; else hi=mid.time;
        }
        return m.step(a,(lo+hi)*.5,w);
    }
    void observe(const Point& a,const Point& b) {
        auto& f=b.f;
        int before=a.f.mask(),after=f.mask();
        if(!before && !after){
            e.open=max(e.open,-max(f.x,f.y));
            return;
        }
        if(before!=after){
            if(before) e.cur.peak.observe(b);
            e.change(b,before,after,a.time,b.time);
            if(after) e.cur.peak.observe(b);
            return;
        }
        double l=a.f.slope(before),r=f.slope(before);
        // A flat sampled run retains a single turning point, including
        // when the derivative vanishes exactly on a time node.
        bool crest=l>0 && r<=0;
        bool trough=l<0 && r>=0 && e.falling;
        bool turn=(crest||trough) && max(abs(l),abs(r))>1e-10;
        Point pivot;
        if(turn) pivot=root(a,b,[&](const Point& p){return p.f.slope(before);});
        double df=force_rate(b);
        if(df<=0 && force_rate(a)>0) {
            auto top=root(a,b,[&](const Point& p){return force_rate(p);});
            if(turn && pivot.time<top.time){
                e.cur.peak.observe(pivot,false);
                e.turn(pivot,crest);
                e.cur.peak.observe(pivot,false);
                turn=false;
            }
            e.cur.peak.observe(top,false);
        }
        if(turn){
            e.cur.peak.observe(pivot,false);
            e.turn(pivot,crest);
            e.cur.peak.observe(pivot,false);
        }
        e.cur.peak.observe(b);
    }
    void advance(Point& p,double t) {
        if(p.time<m.decay && t>m.decay) {
            advance(p,m.decay);
            if(stop) return;
        }
        Work w;
        auto b=m.step(p,t,w);
        if(split(p,b) && t-p.time>1e-10){
            advance(p,(p.time+t)*.5);
            if(!stop) advance(p,t);
            return;
        }
        observe(p,b);
        audit.update(m,b,w);
        bounds.sample(m,b);
        if(trace.fp) trace.save(m,b,audit.sum);
        stop=stopped(b);
        p=b;
    }
    double integrate(){
        State u{-m.V*m.tc,0,m.s0,-m.V,0,m.sd0};
        Motion b=m.motion(0);
        Point p{0,u,m.eval(u,b),b};
        // Python has already bracketed the first closing root. Choose
        // the compressing side of an exact contact for event accounting.
        if(abs(p.f.x)<1e-13 && p.f.q>0) p.f.x=1e-300;
        if(abs(p.f.y)<1e-13 && p.f.r>0) p.f.y=1e-300;
        if(!p.f.mask() || max(p.f.x,p.f.y)>1e-10){
            std::cerr<<"invalid touchdown "<<m.id<<"\n";exit(2);
        }
        e.change(p,0,p.f.mask(),0,0);
        e.cur.peak.observe(p);
        audit.first=m.energy(p);
        bounds.sample(m,p);
        if(trace.fp) trace.save(m,p,audit.sum);
        long n=std::lround(m.duration/m.dt);
        if(abs(n*m.dt-m.duration)>1e-9 || n<1 || tail.period<1) exit(2);
        for(long i=1;i<=n;i++){
            advance(p,i*m.dt);
            if(stop) break;
            if(i>=tail.start) tail.observe(i,p);
        }
        if(!e.flight) e.close(p.time,p.f.mean(),0);
        trace.finish(m,e,p.time,bounds.azt);
        return p.time;
    }

    void report(double end) const {
        int best=e.largest(),first=0;
        const auto& c=e.cycles;
        for(size_t j=1;j<c.size() && c[j].ep==1;++j)
            if(c[j].peak.force>c[first].peak.force) first=int(j);
        const auto& h=c[best].peak;
        const auto& q=c.front().peak;
        double ke=.5*m.m*m.V*m.V;
        printf("{\"id\":\"%s\",\"stop\":\"%s\",\"end_s\":%.16g,",m.id.c_str(),stop?stop:"",end);
        auto number=[](const char* key,double x){printf("\"%s\":%.16g,",key,x);};
        auto flag=[](const char* key,bool x){printf("\"%s\":%s,",key,x?"true":"false");};
        if(c.front().closed) {
            number("Q",q.force);number("Q_s",q.time);number("Q_node",q.node);
        } else printf("\"Q\":null,\"Q_s\":null,\"Q_node\":null,");
        number("P1",c[first].peak.force);number("P1_s",c[first].peak.time);
        number("P",h.force);number("P_s",h.time);
        double node=0;
        for(auto& v:c) node=max(node,v.peak.node);
        number("P_node",node);
        number("peak_episode",c[best].ep);number("peak_cycle",c[best].no);
        flag("tie",e.tied(best));flag("grazing",e.uncertain);flag("clamp",bounds.clamped);
        if(e.release<0) printf("\"release_s\":null,"); else number("release_s",e.release);
        number("returns",e.ep-1);
        number("az",bounds.az);number("az_s",bounds.azt);number("T_at_az",bounds.Taz);
        number("leg_N",bounds.foot);number("leg_mm",1000*bounds.leg);
        number("s_min_mm",1000*bounds.smin);number("s_max_mm",1000*bounds.smax);
        number("s_at_P_mm",1000*h.stroke);number("R_min",bounds.rmin);number("R_max",bounds.rmax);
        number("pitch_load_Nm",bounds.pitch);
        number("energy_J",audit.residual);number("energy_rel",audit.residual/ke);
        number("max_input_J",audit.gross);number("energy_input_rel",audit.residual/(audit.gross+ke));
        number("thrust_J",audit.sum.thrust);number("base_J",audit.sum.base);
        number("leg_loss_J",audit.sum.leg);number("guide_loss_J",audit.sum.guide);
        number("actuator_J",audit.sum.actuator);
        number("tail_m",max(tail.pos[0],tail.pos[1]));number("tail_m_s",max(tail.vel[0],tail.vel[1]));
        number("tail1_m",tail.pos[0]);number("tail2_m",tail.pos[1]);
        number("tail1_m_s",tail.vel[0]);number("tail2_m_s",tail.vel[1]);
        flag("tail_contact",tail.contact && !stop);number("tail_peak_N",tail.peak);
        printf("\"events\":[");
        bool comma=false;
        for(auto& a:e.events){
            printf("%s[%.14g,%d,%d,%.14g,%.14g,%.9g,%.9g,%.9g,%.9g]",comma?",":"",
                   a.t,a.old,a.now,a.left,a.right,-a.x,-a.y,a.q,a.r);
            comma=true;
        }
        printf("],\"cycles\":[");
        comma=false;
        for(auto& a:c){
            auto& p=a.peak;
            printf("%s[%d,%d,%.14g,%.14g,%.16g,%.14g,%.12g,%.14g,%.12g,%d,%.10g,%.10g,%.9g,%.9g,%.9g,%.9g,%d]",
                   comma?",":"",a.ep,a.no,a.start,a.end,p.force,p.time,a.crest,a.tcrest,a.trough,p.mask,
                   p.ff,p.fr,-p.x,-p.y,p.q,p.r,a.closed);
            comma=true;
        }
        puts("]}");
    }
};
} // namespace
#ifndef LANDING_TEST
int main(){
    Input d;
    while(d.read(std::cin)){
        Run run(d);
        run.report(run.integrate());
    }
    return std::cin.eof()?0:2;
}
#endif
