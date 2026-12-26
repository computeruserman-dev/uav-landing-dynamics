// Additional diagnostics on an accepted outer step. No feedback to the integrator.
// Cubic Hermite interpolation of guide displacement, then differentiate for velocity.
auto inspect = [&](const Point& a, const Point& b, double h, double t0) {
    const double u = a.u[3], v = h*a.u[7];
    const double w = 3*(b.u[3]-u)-2*v-h*b.u[7], x = 2*(u-b.u[3])+v+h*b.u[7];
    auto guide = [&](double f) {
        if (f < 0 || f > 1) return;
        double s = u+f*(v+f*(w+f*x)), sd = (v+f*(2*w+3*f*x))/h;
        double r = L.mp*L.g + L.k*s + L.c*sd;
        double time = t0+h*f;
        if(s>top){top=s; topTime=time;}
        if(s<bottom){bottom=s; bottomTime=time;}
        if(r<lowest){lowest=r; lowTime=time;}
    };
    auto roots = [&](double A, double B, double C) {
        double disc=B*B-4*A*C;
        if (disc<0) return;
        double q=-.5*(B+copysign(sqrt(disc),B));
        if(A!=0) guide(q/A);
        if(q!=0) guide(C/q);
    };
    if(L.k) {
        guide(0); guide(1);
        roots(3*x,2*w,v);
        roots(3*L.k*x,2*L.k*w+6*L.c*x/h,L.k*v+2*L.c*w/h);
    }
    // Evaluate each foot gap and its derivative together at interior points.
    for(double f: {FRACTIONS}){
        double force=0;
        for(int i=0;i<4;i++){
            const double start=a.gap[i], diff=b.gap[i]-start;
            const double d0=h*a.rate[i], d1=h*b.rate[i];
            const double e=3*diff-2*d0-d1, g=d0+d1-2*diff;
            const double gap=start+f*(d0+f*(e+f*g)), rate=(d0+f*(2*e+3*f*g))/h;
            if(gap<0) force+=-L.kg*gap*max(0.,1-L.alpha*rate);
            if(-gap>deep){deep=-gap; deepTime=t0+h*f;}
        }
        if(force>high){high=force; highTime=t0+h*f;}
    }
};
