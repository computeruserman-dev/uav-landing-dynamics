"""Trace comparisons in the text to existing records at their archived precision."""
from statistics import median
from selection_claims import H076, VERSION as H078
from range_claims import VERSION as H079

LEDGER = 'docs/research/landing_design/claims.csv'


def comparisons(c, rows, unique):
    for e in c.entries:
        e['output_table'] = LEDGER
        if e['tex_command'] in ('SlowWeight', 'SlowAccel', 'SlowLeg', 'SlowStroke', 'SlowMoment'):
            e['tex_label'] = 'tab:loads'
    def add(macro, src, version, key, metric, value, unit, n, dp, label, scope):
        c.add('design.' + macro, label, src, key, metric, value, unit, n, dp, scope,
              macro, experiment='H080')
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
