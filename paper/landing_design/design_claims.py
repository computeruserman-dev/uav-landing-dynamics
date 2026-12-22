"""Trace comparisons in the text to existing records at their archived precision."""
from statistics import median
from selection_claims import H076, VERSION as H078
from range_claims import VERSION as H079

LEDGER = 'docs/research/landing_design/claims.csv'


def comparisons(c, rows, unique):
    for e in c.entries:
        e['output_table'] = LEDGER
        if e['tex_command'] in ('GuideGain', 'SpringMax', 'SpringEnd', 'SpringAt', 'LocalFall'):
            e['limitation'] = 'Effective mount potential about equilibrium under pad weight'
        if e['tex_command'] == 'GravityFall':
            e['limitation'] = 'Decrease in aircraft gravitational potential'
        if e['tex_command'] in ('SlowWeight', 'SlowAccel', 'SlowLeg', 'SlowStroke', 'SlowMoment'):
            e['tex_label'] = 'tab:loads'
    handoff = 'H080'

    def add(macro, src, version, key, metric, value, unit, n, dp, label, scope):
        c.add('design.' + macro, label, src, key, metric, value, unit, n, dp, scope,
              macro, experiment=handoff)
        e = c.entries[-1]
        e.update(data_version=version, script='paper/thesis/design_claims.py',
                 output_table=LEDGER, row_key=e['claim_id'])

    src = 'data/rail_controls/factorial_pairs.csv'
    run = 'V100_C25D25_P000'
    ref = unique(src, run=run)
    rigid, passive = float(ref['B_N']), float(ref['C_N'])
    pct = 100*(rigid-passive)/rigid
    assert abs(pct-float(ref['reduction_pct'])) < 1e-10
    add('RailBenefit', src, H076, run, '100(B_N-C_N)/B_N', pct, '%', 1, 1,
        'sec:railpulse', 'Reference train at zero nominal phase')
    src = 'data/rail_selection/mount_requirements.csv'
    a, b = (unique(src, mount=m) for m in ('C20D10', 'C25D25'))
    for name, key, r, s, dp in [('GearSaving', 'C_peak_N', b, a, 2), ('GuideCost', 'max_R_N', a, b, 0)]:
        add(name, src, H076, r[key+'_run']+' minus '+s[key+'_run'], key,
            float(r[key])-float(s[key]), 'N', 24, dp, 'sec:screen', 'Separate maxima over 24 arrivals')
    src = 'data/rail_sensitivity/pad/summary.csv'
    x, y = (unique(src, mount='C20D50', pad_kg='2.35', path=p) for p in ('fixed', 'retuned'))
    add('RetuneSaving', src, H076, 'C20D50,2.35 kg,fixed minus retuned', 'peak_N',
        float(x['peak_N'])-float(y['peak_N']), 'N', 8, 2, 'sec:railproperties',
        'Eight phases, mechanical stroke checked separately')
    src = 'data/mount_selection_loss/rail_case_phase.csv'
    a, b = (unique(src, phase='0', mount=m) for m in ('C25D10', 'C15D10'))
    assert float(a['p_Q']) < float(b['p_Q']) == float(b['p_P']) < float(a['p_P'])
    assert abs(float(b['p_Q'])-float(a['p_Q'])-float(a['delta_Q_N'])) < 1e-9
    add('RailEarly', src, H078, '0,C25D10', 'p_Q', a['p_Q'], 'N', 1, 2,
        'sec:loss', 'At zero phase with 80 ms decay, prior to separation')
    src = 'data/mount_selection_loss/segmentation_summary.csv'
    for suffix, h in [('Raw', '0'), ('Ten', '10'), ('Fifty', '50'), ('Deep', '100')]:
        r = unique(src, rule='eligible', sample='common', threshold_um=h)
        assert int(r['fixed_n']) == 157
        for prefix, key, unit, dp in [('Changes', 'fixed_changed', 'scenarios', 0),
                                     ('Median', 'fixed_median_N', 'N', 2)]:
            if prefix == 'Median' and h in ('0', '100'):
                continue  # Existing CommonRaw and CommonDeep selectors
            add(prefix+suffix, src, H078, 'eligible,common,'+h, key, r[key], unit, r['fixed_n'],
                dp, 'sec:loss', 'Same closed-cycle sample at all four thresholds in micrometers')
    src = 'data/speed_range_selection/phase_dominance.csv'
    complete = [r for r in rows(src) if r['status']=='complete']
    changed = [float(r['loss_N']) for r in complete if r['j_Q']!=r['j_P']]
    summary = 'data/speed_range_selection/single_summary.csv'
    for key, values in [('all', [float(r['loss_N']) for r in complete]), ('changed', changed)]:
        assert median(values) == float(unique(summary, subset=key)['loss_median_N'])
    add('ChangedMedian', src, H079, 'complete,j_Q != j_P', 'median(loss_N)', median(changed),
        'N', len(changed), 2, 'sec:loss', 'Only different choices at a single speed')
    src = 'data/speed_range_selection/single_fixed.csv'
    case = dict(base='rail_pitch', ms='80.0')
    r = unique(src, V='0.3', **case)
    assert (r['j_Q'], r['j_P']) == ('C20D10', 'C20D50')
    assert r['feasible'] == unique('data/speed_range_selection/range_decisions.csv', **case)['feasible']
    for name, m in [('RestrictedFirst', 'Q'), ('RestrictedFull', 'P')]:
        key = 'P_j'+m
        add(name, src, H079, 'rail_pitch,80,0.3,'+r['j_'+m], key, r[key], 'N', 24, 2,
            'app:decision', 'Restricted to the six ten-speed mounts, scored at one speed')
    src = 'data/speed_range_selection/range_by_mount.csv'
    a, b = (unique(src, mount=r['j_'+m], **case) for m in 'QP')
    assert a['eligible'] == b['eligible'] == 'True'
    assert float(b['P']) > float(a['P']) and float(r['P_jQ']) > float(r['P_jP'])
    add('RangeOther', src, H079, 'rail_pitch,80,C20D50', 'P', b['P'], 'N', 240, 2,
        'app:decision', 'Full range for the same installation')
    add('RangeAdvantage', src, H079, 'rail_pitch,80,C20D50 minus C20D10', 'P',
        float(b['P'])-float(a['P']), 'N', 240, 2, 'sec:range', 'Worst full peaks across ten speeds')
    src = 'data/speed_range_selection/prefix_summary.csv'
    r = unique(src, V='0.5')
    add('FixedPrefixNext', src, H079, 'V=0.5', 'fixed_changed', r['fixed_changed'],
        'groups', r['n'], 0, 'sec:range', 'Fixed ten-speed candidates, scored through 0.50 m/s')

    # H084 retains the original phase and travel settings for the primary decisions.
    handoff = 'H084'
    revision = '08c036eb519839ed2f9241dfdaaa0ae7d49d2330'
    phase = 'data/landing_design/phase_check.csv'
    table = [r for r in rows(phase) if r['grid'] == 'final']
    base, probe = [[r for r in table if r['phases'] == n] for n in ('24', '25')]
    assert len(base) == len(probe) == 159
    for name, sample, selector in [('Lower', [r for r in base if float(r['V']) <= .30], 'V <= 0.30'),
                                   ('Upper', [r for r in base if float(r['V']) >= .50], 'V >= 0.50')]:
        for suffix, value, unit, digits in [
                ('Count', len(sample), 'scenarios', 0),
                ('Changes', sum(r['changed'] == 'True' for r in sample), 'scenarios', 0),
                ('Median', median(float(r['loss_N']) for r in sample), 'N', 2)]:
            add(name+suffix, phase, revision, '24,final,'+selector, suffix, value, unit,
                len(sample), digits, 'sec:loss', 'Review of sampled speeds with agreements retained')
    add('ProbeMedian', phase, revision, '25,final', 'median(loss_N)',
        median(float(r['loss_N']) for r in probe), 'N', len(probe), 2, 'sec:loss',
        'Review of the 91.5 degree probe in single-speed decisions')
    for prefix, speed, ms in [('First', '0.05', '200.0'), ('Whole', '0.075', '60.0')]:
        for n, suffix in [('24', 'Before'), ('25', 'After')]:
            r = unique(phase, base='vessel_pitch', V=speed, ms=ms, phases=n, grid='final')
            key = ','.join(['vessel_pitch', speed, ms, n, 'final'])
            add('Probe'+prefix+suffix, phase, revision, key, 'loss_N', r['loss_N'], 'N', n, 3,
                'app:decision', 'Review of the two vessel scenarios that changed winner')
    close = unique(phase, base='vessel_pitch', V='0.075', ms='60.0', phases='25', grid='final')
    add('ProbeGap', phase, revision, 'vessel_pitch,0.075,60.0,25,final', 'P_gap_N', close['P_gap_N'], 'N', 25, 5,
        'app:decision', 'Review of the last vessel contrast, second place within 0.5 percent')

    key = 'rail_pitch,0.2,60.0,24,final'
    r = unique(phase, base='rail_pitch', V='0.2', ms='60.0', phases='24', grid='final')
    for macro, metric in [('ContactFirst', 'P_jQ_N'), ('ContactFull', 'P_N'), ('ContactLoss', 'loss_N')]:
        add(macro, phase, revision, key, metric, r[metric], 'N', 24, 2, 'sec:loss',
            'Review example selected after the sweep, no return at any phase')
    travel = 'data/landing_design/travel_check.csv'
    for g, name in [('previous', 'OldTravel'), ('final', 'NewTravel')]:
        r = unique(travel, down_mm='25.03', grid=g)
        add(name, travel, revision, '25.03,'+g, 'C25D10_max_mm', r['C25D10_max_mm'],
            'mm', 240, 6, 'app:decision', 'Review of rail at 80 ms, measured from equilibrium')
    add('TravelMargin', travel, revision, '25.03,final', 'down_mm - C25D10_max_mm',
        25.03-float(r['C25D10_max_mm']), 'mm', 240, 5, 'app:decision',
        'Review of the illustrative travel allowance only')
    add('TravelLoad', travel, revision, '25.03,final', 'P_N', r['P_N'], 'N', 240, 2,
        'sec:range', 'Review of rail at 80 ms, alternative allowance')
    for mount, first, second, name in [('C25D10','255','270','PhaseGapA'),
                                       ('C15D10','270','255','PhaseGapB')]:
        src = 'data/mount_selection_loss/rail_case_phase.csv'
        a, b = [float(unique(src, mount=mount, phase=p)['p_P']) for p in (first, second)]
        add(name, src, H078, ','.join([mount,first,second]), 'difference in p_P', a-b,
            'N', 2, 5, 'app:decision', 'Review of unrounded maxima at two adjacent phases')
    src = 'data/mount_selection_loss/energy_interval_check.csv'
    r = unique(src, label='L03', side='p', segment='trough_to_P')
    add('PotentialDuration', src, H078, 'L03,p,trough_to_P', '1000(end_s - max_spring_s)',
        1000*(float(r['end_s'])-float(r['max_spring_s'])), 'ms', 1, 2, 'sec:later',
        'Review interval from the relative stroke maximum to the second peak')
