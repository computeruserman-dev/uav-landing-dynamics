"""Apply the declared common-grid gates before computing screen outcomes."""
from design import G

def direction(g):
    if g is None:
        return 'unresolved'
    return 'reduction' if g>.5 else 'amplification' if g<-.5 else 'within_band'

def gain(r,p):
    return 100*(1-p/r) if r and r>1e-7 and p is not None else None

def margins(d):
    return [200-d['P'],20-d['leg_mm'],*(x-d['s_max_mm'] for x in (15,20,25,30)),
            20+d['s_min_mm'],d['R_min']]

def steady(d):
    return d['stop'] or (d['tail_contact'] and d['tail_m']<=G['tail_m'] and d['tail_m_s']<=G['tail_m_s'])

def near(a,b,limit=0):
    return (a-limit)*(b-limit)<0 or abs(b-limit)<=abs(b-a)

def check(a,b,elastic):
    errors=[]
    if max(a['energy_rel'],b['energy_rel'])>G['energy_relative']:
        errors.append('energy')
    if a['stop']!=b['stop'] or abs(a['end_s']-b['end_s'])>G['event_s']:
        errors.append('stop')
    if a['grazing'] or b['grazing']:
        errors.append('grazing')
    if (a['returns']!=b['returns'] or len(a['events'])!=len(b['events']) or
        any(i[1:3]!=j[1:3] or abs(i[0]-j[0])>G['event_s'] for i,j in zip(a['events'],b['events']))):
        errors.append('events')
    if a['peak_episode']!=b['peak_episode']:
        errors.append('episode')
    for k in ('Q','P1','P'):
        if a[k] is None or b[k] is None:
            if a[k]!=b[k]:
                errors.append(k)
        elif abs(a[k]-b[k])>max(G['force_relative']*abs(b[k]),G['force_floor_N']):
            errors.append(k)
    if max(abs(a[k]-b[k]) for k in ('leg_mm','s_min_mm','s_max_mm'))>G['travel_mm']:
        errors.append('travel')
    if not steady(a) or not steady(b):
        errors.append('tail')
    if not (a['stop'] or b['stop']):
        if any(near(x,y) for x,y in list(zip(margins(a),margins(b)))[:8 if elastic else 2]):
            errors.append('eligibility')
    return errors

def issues(r,p,R,P):
    reason=['r_'+s for s in check(r,R,False)]+['p_'+s for s in check(p,P,True)]
    if not any(t['stop'] for t in (r,p,R,P)):
        for k in ('Q','P'):
            a,b=gain(r[k],p[k]),gain(R[k],P[k])
            if a is not None and b is not None and (near(a,b,.5) or near(a,b,-.5)):
                reason.append(k+'_band')
    return reason

def merge(d,threshold):
    """Merge falls strictly shallower than threshold. Never merge across flight."""
    index=1
    first=0.
    peak=None
    for c in d['cycles']:
        if c[1]==1:
            index=1
        if c[0]==1 and index==1:
            first=max(first,c[4])
        if c[0]==d['peak_episode'] and c[1]==d['peak_cycle']:
            peak=index
        if c[-1]==1 and c[6]-c[8]>=threshold:
            index+=1
    return first,peak

def paired(r,p,R,P):
    reasons=issues(r,p,R,P)
    stopped='both_stop' if R['stop'] and P['stop'] else 'rigid_stop' if R['stop'] else 'passive_stop' if P['stop'] else ''
    status=('window_unresolved' if any(x.endswith('_tail') for x in reasons) else
            'eligibility_unresolved' if reasons and all(x.endswith('_eligibility') for x in reasons) else
            'numerical_unresolved' if reasons else stopped or 'complete')
    out=dict(status=status,reason='|'.join(reasons),r_stop=R['stop'],p_stop=P['stop'],
             r_id=R['id'],p_id=P['id'],r_previous=r['id'],p_previous=p['id'])
    if status!='complete':
        return out
    for k,name in [('Q','G1'),('P1','G_episode'),('P','G')]:
        x,y=gain(r[k],p[k]),gain(R[k],P[k])
        out[name]=y
        out[name+'_class']=direction(y) if direction(x)==direction(y) else 'unresolved'
        out[name+'_drift']=abs(y-x) if x is not None and y is not None else None
    first,whole=out['G1_class'],out['G_class']
    rev=first=='reduction' and whole=='amplification'
    out['comparison']='first_to_full_reversal' if rev else first+'_to_'+whole
    out['delta_N']=P['P']-R['P']
    for name,d,e in [('r',R,r),('p',P,p)]:
        for field in ('Q','P1','P','peak_cycle','peak_episode','returns','leg_mm','s_max_mm','s_min_mm','R_min','leg_N','pitch_load_Nm','az','P_s','Q_s','T_at_az'):
            out[name+'_'+field]=d[field]
        for field in ('P','leg_mm','s_max_mm','s_min_mm','R_min'):
            out[name+'_'+field+'_drift']=abs(d[field]-e[field])
        out[name+'_load_margin_N']=200-d['P']
        out[name+'_leg_margin_mm']=20-d['leg_mm']
        out[name+'_ok']=min(margins(d)[:2])>=0
    out.update(down_margin_mm=25-P['s_max_mm'],up_margin_mm=20+P['s_min_mm'],
               tension_N=max(0,-P['R_min']),eligible=eligible(P),relaxed=eligible(P,tension=True))
    stable=not (p['tie'] or P['tie'] or p['peak_cycle']!=P['peak_cycle'])
    out['peak_origin']=('ambiguous' if not stable else 'after_full_separation' if P['peak_episode']>1
                        else {1:'first_cycle',2:'second_same_episode'}.get(P['peak_cycle'],'later_same_episode'))
    exceed=next((c for c in P['cycles'] if c[4]>R['P']),None)
    out['cross_episode'],out['cross_cycle']=exceed[:2] if exceed else (None,None)
    if first!='unresolved':
        for k in ('P','P1'):
            Lp,Lr=P[k]-P['Q'],R[k]-R['Q']
            assert abs((P[k]-R[k])-(P['Q']-R['Q']+Lp-Lr))<1e-10
            out[k+'_Lp'],out[k+'_Lr']=Lp,Lr
        if rev:
            assert out['P_Lp']-out['P_Lr']>R['Q']-P['Q']
        for threshold in G['shallow_mm']:
            label=str(round(threshold*1000))
            v,j=merge(P,threshold)
            u,i=merge(R,threshold)
            out.update({'Qp_'+label:v,'Qr_'+label:u,'cycle_'+label:j,
                        'rigid_cycle_'+label:i,'G1_'+label:gain(u,v)})
        out['cycle_sensitive']=any(out['cycle_'+s]!=P['peak_cycle'] for s in ('10','50','100'))
    return out

def eligible(d,mm=25,tension=False):
    return min(margins(d)[:2])>=0 and d['s_max_mm']<=mm and d['s_min_mm']>=-20 and (tension or d['R_min']>=0)
