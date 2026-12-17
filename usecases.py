import copy, itertools, datetime as dt
import engine as E
from engine import D

SA = 'Commercial standalone (REP other than RREP)'
RR = 'Commercial units in residential project (RREP)'
MX = 'Mixed-use REP (commercial above 15%)'
OP, JA, JR, LT = 'Outright purchase', 'JDA area-share', 'JDA revenue-share', 'Long-term lease (30+ yrs)'
SB, SAC, LS, PL = 'Sell before CC', 'Sell after CC', 'Lease', 'Sell developed plots'
OWN, OL, LH = 'Own use (not sold or let)', 'Own land (already held)', 'Assignment of leasehold rights'
NOW = D(2026, 12, 15)


def P(pt=SA, lr=OP, ex=SB, **kw):
    p = dict(project_type=pt, state='Haryana', entity_type='Company', land_route=lr, exit_type=ex, as_on=NOW,
             features=(), dates={}, supplier_state=None, project_cost=1000)
    p.update(kw)
    return p


def C(cid, rnd, desc, prof, **exp):
    return dict(id=cid, round=rnd, desc=desc, prof=prof, exp=exp)


R1 = [
    C('R1-01', 1, 'Standalone commercial, bought land, sells before completion', P(),
      req=['LAND-01', 'CONS-01', 'CONS-02 v2', 'ITC-01', 'SALE-01', 'SALE-04'],
      no=['LAND-02', 'LAND-03', 'LAND-04', 'LAND-05', 'LAND-09', 'ITC-02', 'ITC-03', 'LEASE-01', 'SALE-02', 'SALE-03', 'CONS-03', 'GEN-01']),
    C('R1-02', 1, 'Standalone commercial on JDA (area share), sells before completion', P(lr=JA),
      req=['LAND-02 v2', 'LAND-03', 'CONS-01', 'CONS-02 v2', 'ITC-01', 'SALE-01', 'SALE-04'],
      no=['LAND-01', 'LAND-04', 'LAND-05', 'LAND-09', 'SALE-02'],
      flag={'LAND-02 v2': 'Contested', 'SALE-01': 'Depends on SALE-04', 'LAND-03': 'Depends on SALE-04'}),
    C('R1-03', 1, 'Standalone commercial on JDA (revenue share)', P(lr=JR),
      req=['LAND-04', 'SALE-01'], openq=['LAND-04'], no=['LAND-02', 'LAND-03', 'LAND-01']),
    C('R1-04', 1, 'Standalone commercial on a 30-year land lease', P(lr=LT),
      req=['LAND-05', 'LAND-06', 'ITC-01', 'SALE-01'], openq=['LAND-06'], no=['LAND-01', 'LAND-02']),
    C('R1-05', 1, 'Office building built to let (outright land)', P(ex=LS),
      req=['LAND-01', 'CONS-01', 'ITC-02', 'LEASE-01', 'LEASE-02', 'LEASE-03', 'ITC-04'], openq=['ITC-04'],
      no=['SALE-01', 'ITC-01', 'SALE-03', 'ITC-03'], flag={'ITC-02': 'Retrospective'}),
    C('R1-06', 1, 'Completed building sold after completion certificate', P(ex=SAC),
      req=['LAND-01', 'CONS-01', 'ITC-03', 'SALE-03'], no=['SALE-01', 'ITC-01', 'LEASE-01', 'ITC-02'],
      itc={'ITC-03': 'Reversal'}),
    C('R1-07', 1, 'Mixed exits: some sold before CC, some after, some let', P(ex=LS if False else {SB, SAC, LS}),
      req=['ITC-01', 'ITC-02', 'ITC-03', 'ITC-06', 'SALE-01', 'SALE-03', 'LEASE-01']),
    C('R1-08', 1, 'Exit type not yet known', P(ex=None),
      range_has=['SALE-01', 'SALE-03', 'SALE-05', 'LEASE-01', 'ITC-01', 'ITC-02', 'ITC-03'],
      range_not=['LAND-01', 'CONS-01', 'CONS-02 v2']),
    C('R1-09', 1, 'Land route not yet known', P(lr=None),
      range_has=['LAND-01', 'LAND-02 v2', 'LAND-03', 'LAND-04', 'LAND-05'], range_not=['CONS-01', 'SALE-01', 'ITC-01']),
    C('R1-10', 1, 'As on 1 Jun 2018 (JDA, before the 2019 regime)', P(lr=JA, as_on=D(2018, 6, 1)),
      req=['LAND-02 v1', 'CONS-02 v1'], nm=['SALE-01', 'CONS-01', 'ITC-01', 'LAND-03'], no=['LAND-02 v2'],
      rate={'CONS-02 v1': '28%'}),
    C('R1-11', 1, 'Cement, as on 21 Sep 2025', P(as_on=D(2025, 9, 21)),
      req=['CONS-02 v1'], no=['CONS-02 v2'], rate={'CONS-02 v1': '28%'}),
    C('R1-12', 1, 'Cement, as on 22 Sep 2025', P(as_on=D(2025, 9, 22)),
      req=['CONS-02 v2'], no=['CONS-02 v1'], rate={'CONS-02 v2': '18%'}),
    C('R1-13', 1, 'Planning date in 2028', P(as_on=D(2028, 6, 1)), req=['SALE-01'], banner='later changes'),
    C('R1-14', 1, 'Commercial units in a residential project, outright land', P(pt=RR),
      req=['LAND-01', 'CONS-01', 'CONS-02 v2', 'CONS-03', 'SALE-02', 'SALE-04'], no=['ITC-01', 'SALE-01', 'LAND-02', 'SALE-03']),
    C('R1-15', 1, 'RREP on JDA (area share)', P(pt=RR, lr=JA),
      req=['LAND-09', 'LAND-08', 'CONS-01', 'SALE-02'], openq=['LAND-08'], no=['LAND-02 v2', 'LAND-03', 'LAND-04']),
    C('R1-16', 1, 'RREP on a 30-year land lease', P(pt=RR, lr=LT), req=['LAND-09', 'SALE-02'], no=['LAND-05', 'LAND-01']),
    C('R1-17', 1, 'RREP, sold after completion', P(pt=RR, ex=SAC),
      req=['SALE-03', 'ITC-03', 'LAND-01', 'CONS-01'], no=['CONS-03', 'SALE-02']),
    C('R1-18', 1, 'RREP commercial units let out', P(pt=RR, ex=LS),
      req=['LEASE-01', 'ITC-02', 'CONS-01'], no=['CONS-03', 'SALE-02']),
    C('R1-19', 1, 'Mixed-use project, commercial above 15%', P(pt=MX),
      req=['LAND-01', 'CONS-01', 'ITC-01', 'SALE-01', 'ITC-05'], no=['SALE-02', 'CONS-03']),
    C('R1-22', 1, 'Developed commercial plots sold (no building)', P(ex=PL),
      req=['SALE-05', 'LAND-01'], no=['SALE-01', 'ITC-01', 'SALE-03']),
    C('R1-23', 1, 'Land lease plus premium FSI bought from the municipal corporation', P(lr=LT, features=('premium_fsi',)),
      req=['LAND-05', 'LAND-06', 'LAND-07'], openq=['LAND-07']),
    C('R1-24', 1, 'Same project without premium FSI', P(), no=['LAND-07']),
    C('R1-25', 1, 'Project type unknown (commercial share not given)', P(pt=None),
      range_has=['SALE-01', 'SALE-02', 'ITC-01', 'CONS-03'], range_not=['LAND-01', 'CONS-02 v2']),
    C('R1-26', 1, 'Different dates per rule: JDA 2018, cement across Sep 2025, bookings 2026',
      P(lr=JA, dates={'transfer_date': D(2018, 6, 1), 'supply_date': (D(2025, 6, 1), D(2026, 6, 1)), 'booking_date': D(2026, 3, 1)}),
      req=['LAND-02 v1', 'CONS-02 v1', 'CONS-02 v2', 'SALE-01'], no=['LAND-02 v2'], split=['CONS-02']),
    C('R1-27', 1, 'Developer registered in Maharashtra, project in Karnataka', P(state='Karnataka', supplier_state='Maharashtra'),
      req=['GEN-01']),
    C('R1-28', 1, 'Ongoing RREP that opted for old rates', P(pt=RR, features=('old_rate_option',)),
      req=['SALE-06'], no=['SALE-02', 'CONS-03']),
]
R2 = [
    C('R2-01', 2, 'JDA area share, building let out', P(lr=JA, ex=LS),
      req=['LAND-02 v2', 'LAND-03', 'ITC-02', 'LEASE-01'], no=['SALE-01', 'ITC-01']),
    C('R2-02', 2, 'RREP on revenue-share JDA', P(pt=RR, lr=JR), req=['LAND-09', 'SALE-02'], no=['LAND-04', 'LAND-02']),
    C('R2-03', 2, 'Mixed-use REP on JDA, sells and lets', P(pt=MX, lr=JA, ex={SB, LS}),
      req=['ITC-05', 'ITC-06', 'ITC-01', 'ITC-02', 'LAND-02 v2', 'LAND-03', 'SALE-01', 'LEASE-01']),
    C('R2-04', 2, 'Land lease, premium FSI, let out', P(lr=LT, ex=LS, features=('premium_fsi',)),
      req=['LAND-05', 'LAND-06', 'LAND-07', 'ITC-02', 'LEASE-01']),
    C('R2-05', 2, 'Plots and building units both sold', P(ex={PL, SB}),
      req=['SALE-05', 'SALE-01', 'ITC-06', 'ITC-01']),
    C('R2-06', 2, 'Inter-state developer, building let out', P(ex=LS, state='Gujarat', supplier_state='Delhi'),
      req=['GEN-01', 'LEASE-01']),
    C('R2-07', 2, 'Old-rate option ticked on a non-RREP project', P(pt=MX, features=('old_rate_option',)),
      req=['SALE-01'], no=['SALE-06']),
    C('R2-08', 2, 'Land route and exit both unknown', P(lr=None, ex=None),
      range_has=['LAND-01', 'LAND-02 v2', 'SALE-01', 'LEASE-01'], range_not=['CONS-01'], questions=['land_route', 'exit_type']),
    C('R2-09', 2, 'JDA signed across the 1 Apr 2019 change', P(lr=JA, dates={'transfer_date': (D(2019, 3, 1), D(2019, 4, 30))}),
      req=['LAND-02 v1', 'LAND-02 v2'], split=['LAND-02']),
    C('R2-10', 2, 'Date before GST', P(as_on=D(2016, 12, 1)), banner='not in force'),
    C('R2-11', 2, 'Date in 2030', P(as_on=D(2030, 1, 1)), banner='later changes'),
    C('R2-12a', 2, 'Blocked ITC on let building, as on 1 Jun 2025', P(ex=LS, as_on=D(2025, 6, 1)),
      req=['ITC-02'], note={'ITC-02': 'Safari'}),
    C('R2-12b', 2, 'Blocked ITC on let building, as on 15 Dec 2026', P(ex=LS), req=['ITC-02'], note_none=['ITC-02']),
    C('R2-14', 2, 'Project cost left blank', P(project_cost=None), ask_only=['project_cost'], req=['SALE-01']),
    C('R2-16', 2, 'RREP sells before and after completion', P(pt=RR, ex={SB, SAC}),
      req=['SALE-02', 'SALE-03', 'ITC-06', 'ITC-03', 'CONS-03']),
    C('R2-18', 2, 'RREP on a land lease, units let', P(pt=RR, lr=LT, ex=LS), req=['LAND-09', 'LEASE-01', 'ITC-02']),
    C('R2-20a', 2, 'Sale rate as on 31 Mar 2019', P(as_on=D(2019, 3, 31)), nm=['SALE-01']),
    C('R2-20b', 2, 'Sale rate as on 1 Apr 2019', P(as_on=D(2019, 4, 1)), req=['SALE-01']),
    C('R2-22', 2, 'RREP selling developed plots', P(pt=RR, ex=PL), req=['SALE-05']),
    C('R2-23', 2, 'JDA area share, sold after completion', P(lr=JA, ex=SAC),
      req=['LAND-02 v2', 'LAND-03', 'ITC-03', 'SALE-03'], no=['SALE-01', 'ITC-01']),
]

R3 = [
    C('R3-01', 3, 'Developer builds on land it already owns', P(lr=OL), req=['LAND-01', 'CONS-01', 'ITC-01', 'SALE-01'], no=['LAND-02', 'LAND-05', 'LAND-11']),
    C('R3-02', 3, 'Commercial project with TDR bought from a private seller', P(features=('tdr_purchase',)), req=['LAND-01', 'LAND-10']),
    C('R3-03', 3, 'RREP with TDR bought from a private seller', P(pt=RR, features=('tdr_purchase',)), req=['LAND-12', 'SALE-02'], no=['LAND-10']),
    C('R3-04', 3, 'Site acquired by assignment of an existing leasehold', P(lr=LH), req=['LAND-11', 'CONS-01', 'SALE-01'], no=['LAND-01', 'LAND-05', 'LAND-06']),
    C('R3-05', 3, 'Corporate office building kept for own use', P(ex=OWN), req=['LAND-01', 'CONS-01', 'ITC-07', 'ITC-04'], openq=['ITC-04'], no=['SALE-01', 'ITC-01', 'LEASE-01', 'ITC-02']),
    C('R3-06', 3, 'Own use and let out in the same building', P(ex={OWN, LS}), req=['ITC-06', 'ITC-07', 'ITC-02', 'LEASE-01']),
    C('R3-07', 3, 'Unit sold after completion but an instalment was taken earlier', P(ex=SAC, features=('advance_before_cc',)), req=['SALE-07', 'ITC-03'], no=['SALE-03']),
    C('R3-08', 3, 'RREP, sold after completion with an early instalment', P(pt=RR, ex=SAC, features=('advance_before_cc',)), req=['SALE-07'], no=['SALE-03']),
    C('R3-09', 3, 'Land route unknown (now six routes)', P(lr=None), range_has=['LAND-01', 'LAND-11', 'LAND-02 v2', 'LAND-05'], range_not=['CONS-01']),
    C('R3-10', 3, 'Exit unknown (now includes own use and plots)', P(ex=None), range_has=['ITC-07', 'SALE-05', 'LEASE-01', 'SALE-01'], range_not=['LAND-01']),
    C('R3-11', 3, 'Stress: mixed-use JDA, four exits, premium FSI, TDR, inter-State',
      P(pt=MX, lr=JA, ex={SB, SAC, LS, PL}, features=('premium_fsi', 'tdr_purchase'), state='Gujarat', supplier_state='Delhi'),
      req=['ITC-05', 'ITC-06', 'SALE-01', 'SALE-03', 'SALE-05', 'LEASE-01', 'LAND-02 v2', 'LAND-03', 'LAND-07', 'LAND-10', 'GEN-01'],
      flag={'LAND-02 v2': 'Contested', 'SALE-01': 'Depends on SALE-04'}),
    C('R3-12', 3, 'Same project in 2024: leasehold assignment before the 2026 rulings', P(lr=LH, as_on=D(2024, 6, 1)), req=['LAND-11']),
]

R3 += [
    C('R3-13', 3, 'Building built only to let: no sale or valuation lines', P(ex=LS), no=['SALE-01', 'SALE-02', 'SALE-03', 'SALE-04', 'SALE-07']),
    C('R3-14', 3, 'JDA area share, building let: landowner-share line still flags the land deduction', P(lr=JA, ex=LS),
      req=['LAND-03'], flag={'LAND-03': 'Depends on SALE-04'}, no=['SALE-04']),
]


def _has(res, spec, kinds=None):
    for l in res['lines']:
        if l['kind'] == 'not_modelled':
            continue
        if (l['key'] == spec or l['rid'] == spec) and (kinds is None or l['kind'] in kinds):
            return True
    return False


def _line(res, spec):
    for l in res['lines']:
        if l['kind'] != 'not_modelled' and (l['key'] == spec or l['rid'] == spec):
            return l


def check(case, rows, cfg=E.CFG):
    e, prof = case['exp'], case['prof']
    res = E.run_ranges(rows, prof, cfg)
    fails = []
    inr = lambda spec: any(spec in (k, v['line']['rid']) for k, v in res['ranges'].items())
    for s in e.get('req', []):
        if not _has(res, s):
            fails.append('missing ' + s)
    for s in e.get('no', []):
        if _has(res, s):
            fails.append('should not show ' + s)
    for s in e.get('openq', []):
        if not _has(res, s, {'open_question'}):
            fails.append('not an open question: ' + s)
    for s in e.get('nm', []):
        if not any(l['kind'] == 'not_modelled' and l['rid'] == s for l in res['lines']):
            fails.append('no "not modelled" line for ' + s)
    for s, sub in e.get('flag', {}).items():
        l = _line(res, s)
        if not l or sub not in l['flags']:
            fails.append('flag %s lacks "%s"' % (s, sub))
    for s, sub in e.get('rate', {}).items():
        l = _line(res, s)
        if not l or sub not in l['rate']:
            fails.append('rate of %s lacks %s' % (s, sub))
    for s, sub in e.get('itc', {}).items():
        l = _line(res, s)
        if not l or sub != l['itc']:
            fails.append('itc flag of %s is not %s' % (s, sub))
    for s, sub in e.get('note', {}).items():
        l = _line(res, s)
        if not l or sub not in (l.get('note') or ''):
            fails.append('date note missing on ' + s)
    for s in e.get('note_none', []):
        l = _line(res, s)
        if l and l.get('note'):
            fails.append('unexpected date note on ' + s)
    if e.get('banner') and not any(e['banner'] in b for b in res['banners']):
        fails.append('banner "%s" missing' % e['banner'])
    for s in e.get('split', []):
        if not any(l['rid'] == s and l.get('split') for l in res['lines']):
            fails.append('split dates not shown for ' + s)
    for s in e.get('range_has', []):
        if not inr(s):
            fails.append('not in range: ' + s)
    for s in e.get('range_not', []):
        if inr(s):
            fails.append('wrongly in range: ' + s)
    if 'questions' in e and sorted(res.get('questions', [])) != sorted(e['questions']):
        fails.append('questions %s' % res.get('questions'))
    if e.get('ask_only') and prof.get('project_cost') is None:
        if 'project_cost' not in res.get('ask_only', []):
            fails.append('project_cost not asked without a range')
    return fails, res


def invariants(rows, cfg=E.CFG):
    """Sweep every combination of inputs and test rules that must always hold."""
    import collections
    bad = collections.defaultdict(list)
    n = 0
    types = [SA, RR, MX]
    routes = [OP, JA, JR, LT, OL, LH]
    exitsets = [frozenset(s) for k in (1, 2, 3) for s in itertools.combinations([SB, SAC, LS], k)] + [frozenset({PL}), frozenset({PL, SB}), frozenset({OWN}), frozenset({OWN, LS})]
    dates = [D(2017, 8, 1), D(2018, 6, 1), D(2019, 3, 31), D(2019, 4, 1), D(2025, 9, 21), D(2025, 9, 22), NOW, D(2029, 1, 1)]
    featsets = [(), ('premium_fsi', 'tdr_purchase'), ('old_rate_option',), ('advance_before_cc',)]
    for pt, lr, ex, d, f in itertools.product(types, routes, exitsets, dates, featsets):
        n += 1
        res = E.run(rows, P(pt=pt, lr=lr, ex=set(ex), as_on=d, features=f), cfg)
        L = [l for l in res['lines'] if l['kind'] != 'not_modelled']
        keys = {l['key'] for l in L}
        fam = {l['rid'] for l in L}
        tag = '%s|%s|%s|%s|%s' % (pt[:6], lr[:8], '+'.join(sorted(x[:6] for x in ex)), d, f)
        def b(code):
            if len(bad[code]) < 3:
                bad[code].append(tag)
            else:
                bad[code + '#'].append(1)
        if d >= D(2019, 4, 1):
            if not any(l['stage'] == 'Land' for l in L):
                b('I1 no Land line')
            if not any(l['stage'] == 'Construction' for l in L):
                b('I1 no Construction line')
            if SB in ex and not (fam & {'SALE-01', 'SALE-02', 'SALE-06'}):
                b('I2 sell-before-CC has no sale rate')
            if SAC in ex and not (fam & {'SALE-03', 'SALE-07'}):
                b('I2 sell-after-CC has no sale line')
            if SAC in ex and 'advance_before_cc' in f and ('SALE-03' in fam or 'SALE-07' not in fam):
                b('I2 early instalment not handled')
            if OWN in ex and 'ITC-07' not in fam:
                b('I3 own use has no ITC line')
            if lr == LH and ('LAND-11' not in fam or 'LAND-01' in fam):
                b('I1 leasehold assignment not handled')
            if 'tdr_purchase' in f and not (fam & {'LAND-10', 'LAND-12'}):
                b('I1 TDR purchase not handled')
            if LS in ex and 'LEASE-01' not in fam:
                b('I2 lease has no rent line')
            if PL in ex and 'SALE-05' not in fam:
                b('I2 plot sale has no line')
            if LS in ex and 'ITC-02' not in fam:
                b('I3 lease has no ITC line')
            if SAC in ex and 'ITC-03' not in fam:
                b('I3 sell-after-CC has no ITC line')
            if SB in ex and pt != RR and 'ITC-01' not in fam:
                b('I3 sell-before-CC has no ITC line')
        for l in L:
            if not l['citation'] or not l['source_url']:
                b('I4 line without citation or link: ' + l['key'])
            txt = ' '.join([l.get('treatment') or '', l.get('public') or '', l.get('rate') or '', (l.get('itc_note') or '')])
            if E.INTERNAL.search(txt):
                b('I5 internal wording shown: ' + l['key'])
            if l['status'] == 'Researched' and 'UNVERIFIED' not in l['flags']:
                b('I6 missing UNVERIFIED: ' + l['key'])
            if l['kind'] == 'itc' and not l['headline'].startswith('Credit:'):
                b('I11 ITC line shows no credit treatment: ' + l['key'])
            if l['kind'] == 'open_question' and l['headline'] != 'Open question':
                b('I11 open question shows a rate: ' + l['key'])
            if l['conf'] == 'Low' and l['kind'] != 'open_question':
                b('I7 low-confidence shows a rate: ' + l['key'])
        if 'SALE-04' in fam and SB not in ex:
            b('I12 land deduction note without a sale before completion')
        if {'SALE-01', 'SALE-02'} <= fam:
            b('I8 SALE-01 and SALE-02 together')
        multi = [x for x in {l['rid'] for l in L} if sum(1 for l in L if l['rid'] == x) > 1]
        if multi:
            b('I10 two versions of one rule on a single date: ' + multi[0])
        if 'CONS-03' in fam and 'SALE-02' not in fam and 'SALE-06' not in fam:
            b('I8 CONS-03 without SALE-02')
        if pt == RR and fam & {'LAND-02', 'LAND-04', 'LAND-05', 'LAND-10'} and d >= D(2019, 4, 1):
            b('I8 flat land rule shown for an RREP')
        if 'LAND-01' in fam and fam & {'LAND-02', 'LAND-03', 'LAND-04', 'LAND-05', 'LAND-09', 'LAND-11'}:
            b('I8 outright land with JDA or lease rule')
        if SALE_DEP(L):
            b('I9 contested valuation flag not carried to SALE-01')
    return n, dict(bad)


def SALE_DEP(L):
    s4 = next((l for l in L if l['rid'] == 'SALE-04'), None)
    s1 = next((l for l in L if l['rid'] == 'SALE-01'), None)
    return bool(s4 and s4['raw'].get('open_issue_flag') and s1 and 'Depends on SALE-04' not in s1['flags'])


def gating_tests(rows, cfg=E.CFG):
    out = []
    r2 = copy.deepcopy(rows)
    for r in r2:
        if r['rule_id'] == 'SALE-01':
            r.update(status='Verified', source_excerpt='x', verified_by='t', verified_on=D(2026, 12, 16))
            if r.get('source_type') is not None:
                r['source_type'] = 'Primary (official)'
        if r['rule_id'] == 'CONS-01':
            r.update(status='Verified', source_excerpt=None)
        if r['rule_id'] == 'LAND-01':
            r['status'] = 'Draft'
    res = E.run(r2, P(), cfg)
    s1 = next((l for l in res['lines'] if l['rid'] == 'SALE-01'), None)
    out.append(('Verified row loses UNVERIFIED flag', bool(s1) and 'UNVERIFIED' not in s1['flags']))
    out.append(('Verified row without proof is withheld', not any(l['rid'] == 'CONS-01' for l in res['lines']) and any('withheld' in b for b in res['banners'])))
    out.append(('Draft row is ignored', not any(l['rid'] == 'LAND-01' for l in res['lines'])))
    cfg2 = dict(cfg, today=D(2027, 6, 1))
    res = E.run(rows, P(), cfg2)
    out.append(('Overdue review is flagged', any('REVIEW OVERDUE' in l['flags'] for l in res['lines'])))
    return out


def lint(rows, cfg=E.CFG):
    """Static checks on the table itself."""
    issues = []
    seen = {}
    ids = {r['rule_id'] for r in rows}
    fam = {}
    for r in rows:
        k = (r['rule_id'], r['version'])
        if k in seen:
            issues.append('duplicate row %s' % (k,))
        seen[k] = r
        fam.setdefault(r['rule_id'], []).append(r)
        for f in ('rule_id', 'version', 'stage', 'topic', 'effective_from', 'treatment', 'rate_or_basis', 'itc_flag', 'who_pays', 'citation', 'source_url', 'research_confidence', 'status'):
            if r.get(f) in (None, ''):
                issues.append('%s v%s: empty %s' % (r['rule_id'], r['version'], f))
        if not str(r.get('source_url') or '').startswith('http'):
            issues.append('%s: source_url is not a link' % r['rule_id'])
        if r.get('effective_to') and r['effective_to'] < r['effective_from']:
            issues.append('%s v%s: effective_to before effective_from' % (r['rule_id'], r['version']))
        if 'caveat_public' in r and not r.get('caveat_public'):
            issues.append('%s v%s: no caveat_public' % (r['rule_id'], r['version']))
        if 'source_type' in r and not r.get('source_type'):
            issues.append('%s v%s: no source_type' % (r['rule_id'], r['version']))
        if 'last_checked' in r and not r.get('last_checked'):
            issues.append('%s v%s: no last_checked' % (r['rule_id'], r['version']))
        for f in ('treatment', 'caveat_public', 'itc_note', 'rate_or_basis', 'open_issue_flag', 'topic'):
            if E.INTERNAL.search(str(r.get(f) or '')):
                issues.append('%s v%s: internal wording in %s' % (r['rule_id'], r['version'], f))
        for dep in [x.strip() for x in str(r.get('depends_on') or '').split(',') if x.strip()]:
            if dep not in ids:
                issues.append('%s: depends_on %s does not exist' % (r['rule_id'], dep))
        if r.get('supersedes'):
            sid = str(r['supersedes']).split(' ')[0]
            if sid not in ids:
                issues.append('%s: supersedes unknown %s' % (r['rule_id'], r['supersedes']))
        for t in str(r.get('applies_if_feature') or 'any').replace('&', ' ').split():
            t = t.lstrip('!')
            if t != 'any' and t not in ('premium_fsi', 'old_rate_option', 'tdr_purchase', 'advance_before_cc', 'interstate'):
                issues.append('%s: unknown feature %s' % (r['rule_id'], t))
        if r.get('research_confidence') == 'Low' and r.get('row_type') == 'itc':
            issues.append('%s: low-confidence itc row would show a rate' % r['rule_id'])
    for rid, vs in fam.items():
        vs.sort(key=lambda x: x['effective_from'])
        for a, b in zip(vs, vs[1:]):
            if a.get('effective_to') is None or a['effective_to'] >= b['effective_from']:
                if (a.get('project_type'), a.get('land_route'), a.get('exit_type')) == (b.get('project_type'), b.get('land_route'), b.get('exit_type')):
                    issues.append('%s: versions %s and %s overlap' % (rid, a['version'], b['version']))
            elif (b['effective_from'] - a['effective_to']).days != 1:
                issues.append('%s: gap between versions %s and %s' % (rid, a['version'], b['version']))
    return issues
