"""Compare event sequences and run the H025 numerical gates."""
from math import degrees
from model import (a, bf, freq, g, h, interpolate, kg, kp, limit, m, mp,
                   num, w, zero)


def event(p, tc, foot, kind):
    return dict(elapsed_s=p.t-tc, foot=foot+1, event=kind,
                gap_rate_m_s=p.rates[foot], base_m=p.b, pad_velocity_m_s=p.db-p.u[7],
                stroke_m=p.u[3], stroke_rate_m_s=p.u[7])


def crossings(model, hist, initial):
    """Check each tip independently, including nearly simultaneous strikes."""
    tc = hist[0].t
    events = [event(hist[0],tc,i,'strike') for i in initial]
    active = [i in initial for i in range(4)]
    opened = [False]*4
    warnings = set()
    for j in range(1,len(hist)):
        p,q = hist[j-1],hist[j]
        dt = q.t-p.t
        for i in range(4):
            before, after = p.gaps[i], q.gaps[i]
            if (after < 0) != active[i]:
                def gap(f):
                    return interpolate(model,p,q,f).gaps[i]
                root = zero(gap,0.,1.)
                point = interpolate(model,p,q,root)
                if not active[i] and not opened[i] and j > 1:
                    warnings.add('unresolved_foot_opening')
                if abs(point.rates[i]) < 1e-7:
                    warnings.add('grazing')
                events.append(event(point,tc,i,'release' if active[i] else 'strike'))
                active[i] = not active[i]
                opened[i] = False
            elif j > 1 and p.rates[i]*q.rates[i] < 0:
                # Locate same-side extrema that could hide two roots or a stop.
                f = zero(lambda r: interpolate(model,p,q,r).rates[i],0.,1.)
                extreme = interpolate(model,p,q,f).gaps[i]
                if extreme*after <= 0 or abs(extreme) < num['open_m']:
                    warnings.add('unresolved_tip_extremum')
                if extreme <= -limit:
                    warnings.add('unresolved_gear_stop')
            if after > num['open_m']:
                opened[i] = True
        if p.u[7]*q.u[7] < 0:
            f = zero(lambda r: interpolate(model,p,q,r).u[7],0.,1.)
            s = interpolate(model,p,q,f).u[3]
            if s <= -model.extension or s >= model.compression:
                warnings.add('unresolved_mount_stop')
    events.sort(key=lambda e:e['elapsed_s'])
    # Only a resolved all-open interval splits two aircraft episodes.
    engaged, flights, pending = set(), [], None
    for e in events:
        i = e['foot']
        if e['event'] == 'release':
            engaged.remove(i)
            if not engaged:
                pending = e['elapsed_s']
        else:
            if pending is not None:
                start, end = pending, e['elapsed_s']
                mid = (start+end)/2
                k = min(int(mid/(hist[1].t-tc)),len(hist)-2)
                p,q = hist[k:k+2]
                test = interpolate(model,p,q,(tc+mid-p.t)/(q.t-p.t))
                if min(test.gaps) > num['open_m'] and end-start > num['tie_s']:
                    flights.append((start,end))
                else:
                    warnings.add('unresolved_flight')
                pending = None
            engaged.add(i)
    return events, flights, warnings


def recurrence(hist, n):
    """Max difference between adjacent cycles over the last two comparisons."""
    tail = hist[-3*n-1:]
    dq = dv = 0.
    for i in range(2*n+1):
        u, v = tail[i].u, tail[i+n].u
        dq = max(dq, abs(u[0]-v[0]), bf*abs(u[1]-v[1]), a*abs(u[2]-v[2]), abs(u[3]-v[3]))
        dv = max(dv, abs(u[4]-v[4]), bf*abs(u[5]-v[5]), a*abs(u[6]-v[6]), abs(u[7]-v[7]))
    sustained = all(max(p.gaps)<0 for p in tail)
    return dq, dv, sustained and dq <= num['repeat_m'] and dv <= num['repeat_m_s']


def energy_error(hist, speed):
    """Independent trapezoidal integration of Eq. (24) on output nodes."""
    work = worst = 0.
    for j in range(1,len(hist)):
        p,q = hist[j-1],hist[j]
        work += (p.power+q.power)*(q.t-p.t)/2
        worst = max(worst,abs(q.energy-hist[0].energy-work))
    return worst/(0.5*m*speed**2)


def summary(model, dt, hist, initial, stop):
    start = hist[0]
    tc = start.t
    events, flights, warnings = crossings(model,hist,initial)
    if any(p.clamped for p in hist):
        warnings.add('force_clamp')
    if not stop:
        dq,dv,settled = recurrence(hist,round(1/(dt*freq)))
        if not settled:
            warnings.add('timeout')
        if model.kind == 'A':
            if abs(hist[-1].u[0]-h+m*g/(4*kg)) > num['repeat_m'] or abs(hist[-1].u[4]) > num['repeat_m_s']:
                warnings.add('static')
    else:
        dq = dv = None
        warnings.add(stop)
    energy = energy_error(hist,model.speed)
    if energy > num['balance_relative']:
        warnings.add('energy')
    # First compression minimum following the first unloading step.
    cycle = next((i for i in range(1,len(hist)-1)
                  if hist[i-1].compression > hist[i].compression <= hist[i+1].compression),None)
    if not flights and cycle is None:
        warnings.add('no_first_window')
    end = flights[0][0] if flights else hist[cycle if cycle is not None else -1].t-tc
    peak = max(hist,key=lambda p:p.force)
    first = max((p for p in hist if p.t-tc<=end),key=lambda p:p.force)
    contact = ''.join(str(i+1) for i in initial)
    row = dict(kind=model.kind, step_s=dt, duration_s=hist[-1].t-tc, speed_m_s=model.speed,
               base_phase_deg=model.phase if model.kind!='A' else None,
               contact_s=tc, contact_phase_deg=(model.phase+degrees(w*tc))%360 if model.kind!='A' else None,
               first_feet=contact, closing_m_s=max(-start.rates[i] for i in initial),
               initial_s_m=start.u[3], initial_sd_m_s=start.u[7],
               first_end_s=end, first_N=first.force, first_peak_s=first.t-tc,
               cycle_N=max(p.force for p in hist[:cycle+1]) if cycle is not None else None,
               peak_N=peak.force, peak_s=peak.t-tc, peak_increment_N=peak.force-m*g,
               peak_episode=1+sum(t<=peak.t-tc for _,t in flights),
               recontacts=len(flights), first_recontact_s=flights[0][1] if flights else None,
               az_min_m_s2=min(p.rhs[4] for p in hist), az_max_m_s2=peak.rhs[4],
               stroke_min_m=min(p.u[3] for p in hist), stroke_max_m=max(p.u[3] for p in hist),
               gear_max_m=-min(min(p.gaps) for p in hist),
               min_mount_N=(min(mp*g+kp*p.u[3]+model.cp*p.u[7] for p in hist)
                            if model.isolated else None),
               energy_error=energy, repeat_m=dq, repeat_m_s=dv,
               status=','.join(sorted(warnings)) or 'resolved')
    for i in range(4):
        top = max(hist,key=lambda p:p.loads[i])
        row.update({f'N{i+1}_max_N': top.loads[i], f'N{i+1}_time_s': top.t-tc,
                    f'leg{i+1}_max_m': -min(p.gaps[i] for p in hist),
                    f'gap{i+1}_at_peak_m':peak.gaps[i], f'rate{i+1}_at_peak_m_s':peak.rates[i]})
    return row, events


def sequence(events):
    groups = []
    for e in events:
        if not groups or e['elapsed_s']-groups[-1][0] > num['tie_s']:
            groups.append((e['elapsed_s'],set()))
        groups[-1][1].add((e['foot'],e['event']))
    return groups


def refinement(low,high):
    x,ex = low
    y,ey = high
    seq1,seq2 = sequence(ex),sequence(ey)
    same = [s for t,s in seq1]==[s for t,s in seq2] and x['recontacts']==y['recontacts']
    timing = max(abs(t-u) for (t,_),(u,_) in zip(seq1,seq2)) if same else None
    load = max(abs(x[k]/y[k]-1) for k in ('peak_N','first_N','cycle_N','N1_max_N',
                                         'N2_max_N','N3_max_N','N4_max_N') if y[k] and x[k])
    stroke = max(abs(x[k]-y[k]) for k in ('stroke_min_m','stroke_max_m','gear_max_m'))
    ok = (same and x['status']==y['status']=='resolved' and
          timing <= num['event_s'] and load <= num['peak_relative'] and stroke <= num['travel_m'])
    return dict(sequence_same=same, event_change_s=timing, load_change=load,
                travel_change_m=stroke, passed=ok)
