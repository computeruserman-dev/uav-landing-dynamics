// R1 unit tests independent of the carrier grid and the archived anchors.
#define LANDING_TEST
#include "../engine.cpp"
#include <cassert>

Point point(double t,double d,double side=0) {
    Point p{};
    p.time=t;
    p.f.x=d+side; p.f.y=d-side;
    p.f.ff=load(2500,p.f.x,0,1./3);
    p.f.fr=load(2500,p.f.y,0,1./3);
    return p;
}
Input stationary(){
    Input d{};
    d.id="unit"; d.dt=.00025; d.duration=.125;
    d.m=2.35; d.k=2500; d.V=1; d.trace="-";
    return d;
}
void segments() {
    // One to three maxima followed by unloading minima within one episode.
    for(int n=1;n<=3;n++) {
        Episodes e;
        e.change(point(0,0),0,15,0,0);
        for(int j=0;j<n;j++){
            auto high=point(2*j+1,.002+j*.0005);
            e.cur.peak.observe(high);
            e.turn(high,true);
            if(j+1<n) e.turn(point(2*j+2,.002-1.e-9),false);
        }
        e.change(point(2*n,0),15,0,2*n-1.e-10,2*n);
        assert(int(e.cycles.size())==n && e.ep==1 && e.largest()==n-1);
        assert(e.cycles[0].peak.force==20 && e.cycles.back().closed==2);
        if(n>1) assert(abs(e.cycles[0].crest-e.cycles[0].trough-1.e-6)<1.e-12);
    }
    Episodes e;
    // A foot lifts and returns without incrementing the aircraft clock.
    e.change(point(0,0),0,15,0,0);
    e.change(point(1,.001,-.001),15,14,1,1);
    e.change(point(2,.001,-.001),14,15,2,2);
    assert(!e.flight && e.ep==1 && e.events.size()==3);
    e.cur.peak.observe(point(3,.004));
    e.change(point(4,0),15,0,4,4);
    e.open=.0001;
    e.change(point(5,0),0,15,5,5);
    e.cur.peak.observe(point(6,.004));
    e.change(point(7,0),15,0,7,7);
    assert(e.ep==2 && e.release==4 && !e.uncertain);
    assert(e.tied(e.largest()) && e.cycles[1].no==1);
    e.open=1.e-10;
    e.change(point(8,0),0,15,8,8);
    assert(e.uncertain);
    // A rate clamp does not release a compressed support.
    assert(load(2500,.01,-4,1./3)==0 && point(0,.01).f.mask()==15);
    assert(load(2500,-.01,2,1./3)==0);
    auto d=stationary();
    d.alpha=1./3;
    Model m(d);
    auto clipped=m.eval({-.01,0,0,4,0,0},{});
    assert(clipped.mask()==15 && clipped.force()==0 && clipped.power.leg>0);
    // A constant-height compression plateau generates no spurious cycles.
    Run flat(d);
    auto p=point(0,d.m*g/(4*d.k));
    p.u.z=-p.f.x;
    p.f=m.eval(p.u,{});
    flat.e.change(p,0,15,0,0);
    flat.audit.first=m.energy(p);
    for(int i=1;i<=10;i++) flat.advance(p,d.dt*i);
    assert(flat.e.cycles.empty() && !flat.e.falling);
    assert(std::string(stopped(point(0,.030)))=="leg");
    auto u=point(0,0); u.u.s=-.020;
    assert(std::string(stopped(u))=="up");
    u.u.s=.03;
    assert(std::string(stopped(u))=="down");
}
void benchmark() {
    // No damping or thrust. Compare the continuous turning-point depth
    // against conservation of energy at the rigid surface.
    auto d=stationary();
    Run r(d);
    r.integrate();
    double exact=(d.m*g+std::sqrt(d.m*d.m*g*g+4*d.k*d.m*d.V*d.V))/(4*d.k);
    assert(abs(r.e.cycles.front().peak.force-4*d.k*exact)<1e-5);
    assert(abs(r.e.cycles.front().crest-exact*1000)<1.e-6);
    assert(r.e.release>0 && !r.e.uncertain);
    assert(r.audit.residual<1.e-8);
    auto& release=r.e.events[1];
    assert(release.right-release.left<=1.e-10);
    // A pitched plane puts the next strike close to an output node.
    auto tilted=d;
    tilted.tr=tilted.dt/(2*arm);
    tilted.tc=-arm*tilted.tr;
    Run phased(tilted);
    phased.integrate();
    assert(phased.e.events[0].now==9 && phased.e.events[1].now==15);
    assert(abs(phased.e.events[1].t-tilted.dt)<1e-6);
    // A non-grid thrust endpoint must cut the integration step in two.
    d.decay=.0156;
    Run s(d);
    assert(abs(s.m.thrust(.0078)-d.m*g/2)<1.e-12 && s.m.thrust(.0156)==0);
    auto z=point(0,0);
    z.u.v=-1; z.b=s.m.motion(0); z.f=s.m.eval(z.u,z.b);
    z.f.x=z.f.y=1.e-300;
    s.e.change(z,0,15,0,0);
    s.audit.first=s.m.energy(z);
    s.advance(z,.0155);
    Run t(d); t.e=s.e; t.audit=s.audit;
    auto v=z;
    s.advance(z,.01575);
    t.advance(v,.0156); t.advance(v,.01575);
    assert(z.u.v==v.u.v && s.audit.sum.thrust==t.audit.sum.thrust);
    d.V=4; d.decay=0; Run stop(d);
    double clock=stop.integrate();
    assert(stop.stop && std::string(stop.stop)=="leg" && clock<.01);
    assert(stop.bounds.leg>=.03 && stop.bounds.leg<.030000001);
    assert(stop.e.cycles.front().closed==0);
}
int main(){
    segments();
    benchmark();
}
