"""Tax Goggles rule engine (simulation of the product logic).
Reads the Rules sheet (and Engine_Config if present) and returns roadmap lines for a project profile.
The rule table, not an AI, chooses every rate and citation."""
import datetime as dt, itertools, re
from openpyxl import load_workbook

D = dt.date
VERIFY = 'Kindly Verify Manually'   # label shown on every line that no person has signed off
END = D(9999, 12, 31)
INTERNAL = re.compile(r'RESOLVED|UPDATE 1|CORRECTED|earlier draft|Not confirmed in sources|Confidence lowered|sources read|first draft', re.I)
STAGES = ['General', 'Land', 'Construction', 'ITC', 'Leasing', 'Sale']
CFG = dict(
    rules_checked_on=D(2026, 12, 16), gst_start=D(2017, 7, 1), today=D(2026, 12, 16),
    exit_presets={'Sell and lease': {'Sell before CC', 'Sell after CC', 'Lease'},
                  'Sell before and after CC': {'Sell before CC', 'Sell after CC'}},
    inherits={'Mixed-use REP (commercial above 15%)': 'Commercial standalone (REP other than RREP)'},
    range_inputs=['land_route', 'exit_type', 'project_type'],
)


def _d(v):
    if v is None or v == '':
        return None
    return v.date() if isinstance(v, dt.datetime) else v


def load(path):
    wb = load_workbook(path)
    ws = wb['Rules']
    hdr = [str(c.value).split(' (')[0].strip() if c.value else '' for c in ws[1]]
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        d = dict(zip(hdr, r))
        for k in ('effective_from', 'effective_to', 'verified_on', 'last_checked', 'note_before_date'):
            d[k] = _d(d.get(k))
        d.setdefault('row_type', None)
        rows.append(d)
    lists = {}
    L = wb['Lists']
    for col in L.iter_cols(min_row=1):
        lists[col[0].value] = [c.value for c in col[1:] if c.value]
    cfg = dict(CFG)
    cfg['domains'] = {
        'land_route': [x for x in lists['land_route'] if x != 'any'],
        'project_type': [x for x in lists['project_type'] if x != 'any'],
        'exit_type': [x for x in lists['exit_type'] if x not in ('any', 'Multiple exits') and x not in CFG['exit_presets']],
    }
    return rows, cfg


DOMAINS = dict(
    land_route=['Outright purchase', 'Own land (already held)', 'JDA area-share', 'JDA revenue-share', 'Long-term lease (30+ yrs)', 'Assignment of leasehold rights'],
    project_type=['Commercial standalone (REP other than RREP)', 'Commercial units in residential project (RREP)', 'Mixed-use REP (commercial above 15%)'],
    exit_type=['Sell before CC', 'Sell after CC', 'Lease', 'Sell developed plots', 'Own use (not sold or let)'])


def load_csv(path):
    import csv
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        for d in csv.DictReader(f):
            d = {k: (v if v != '' else None) for k, v in d.items()}
            d['version'] = int(d['version'])
            for k in ('effective_from', 'effective_to', 'verified_on', 'last_checked', 'note_before_date'):
                d[k] = D.fromisoformat(d[k]) if d.get(k) else None
            rows.append(d)
    cfg = dict(CFG)
    cfg['domains'] = {k: list(v) for k, v in DOMAINS.items()}
    return rows, cfg


def usable(r):
    s = r.get('status')
    if s == 'Researched':
        return True
    if s == 'Verified':
        need = all(r.get(k) for k in ('citation', 'source_url', 'source_excerpt', 'verified_by', 'verified_on'))
        st = r.get('source_type')
        if st is not None and not (str(st).startswith('Primary') or str(st).startswith('Court')):
            need = False
        return need
    return False


def cond(cell, val):
    if cell in (None, '', 'any'):
        return True
    return val in [x.strip() for x in str(cell).split('|')]


def feat_ok(cell, feats):
    if cell in (None, '', 'any'):
        return True
    for t in str(cell).split('&'):
        t = t.strip()
        if t.startswith('!'):
            if t[1:] in feats:
                return False
        elif t not in feats:
            return False
    return True


def exit_ok(cell, exits):
    if cell in (None, '', 'any'):
        return True
    vals = [x.strip() for x in str(cell).split('|')]
    if 'Multiple exits' in vals:
        return len(exits) > 1
    return any(v in exits for v in vals)


def flags_of(r, cfg):
    f = []
    if r.get('status') == 'Researched':
        f.append(VERIFY)
    if r.get('research_confidence') == 'Low':
        f.append('LOW CONFIDENCE')
    if r.get('open_issue_flag'):
        f.append(r['open_issue_flag'])
    lc = _d(r.get('last_checked'))
    if lc:
        due = lc + dt.timedelta(days=30 if (r.get('open_issue_flag') or r.get('research_confidence') == 'Low') else 90)
        if due < cfg['today']:
            f.append('REVIEW OVERDUE')
    return ' | '.join(f)


def _overlap(rd, a, b):
    s, e = (rd if isinstance(rd, tuple) else (rd, rd))
    return s <= (b or END) and e >= a


def run(rows, prof, cfg=CFG):
    rows = [r for r in rows]
    feats = set(prof.get('features', ()))
    if prof.get('supplier_state') and prof.get('state') and prof['supplier_state'] != prof['state']:
        feats.add('interstate')
    ex = prof.get('exit_type')
    exits = set(cfg['exit_presets'].get(ex, {ex})) if isinstance(ex, str) else set(ex or ())
    types = [prof.get('project_type')]
    while types[-1] in cfg['inherits']:
        types.append(cfg['inherits'][types[-1]])
    as_on = prof['as_on']
    dates = prof.get('dates', {})
    banners, withheld = [], 0
    if (as_on[0] if isinstance(as_on, tuple) else as_on) < cfg['gst_start']:
        banners.append('GST was not in force on this date (starts 1 Jul 2017)')
    if (as_on[1] if isinstance(as_on, tuple) else as_on) > cfg['rules_checked_on']:
        banners.append('Rules were checked up to %s; later changes are not reflected' % cfg['rules_checked_on'])
    cands = {}
    for r in rows:
        if r.get('status') == 'Verified' and not usable(r):
            withheld += 1
            continue
        if not usable(r):
            continue
        if not any(cond(r.get('project_type'), t) for t in types):
            continue
        if not (cond(r.get('state'), prof.get('state')) and cond(r.get('entity_type'), prof.get('entity_type'))
                and cond(r.get('land_route'), prof.get('land_route')) and exit_ok(r.get('exit_type'), exits)
                and feat_ok(r.get('applies_if_feature'), feats)):
            continue
        cands.setdefault(r['rule_id'], []).append(r)
    if withheld:
        banners.append('%d rule(s) withheld: marked Verified but proof is incomplete' % withheld)
    lines = []
    for rid, vs in cands.items():
        hit = []
        for r in vs:
            key = r.get('date_basis') or 'as_on'
            dv = dates.get(key, as_on)
            if _overlap(dv, r['effective_from'], r.get('effective_to')) and \
               ((dv[1] if isinstance(dv, tuple) else dv) >= cfg['gst_start']):
                hit.append(r)
        if not hit:
            first = min(vs, key=lambda x: x['effective_from'])
            lines.append(dict(key=rid, rid=rid, ver=None, stage=first['stage'], kind='not_modelled', topic=first.get('topic') or rid,
                              rate='Not modelled for this date (table starts %s)' % first['effective_from'],
                              flags='', citation='', source_url='', public='', itc='', depends=''))
            continue
        for r in hit:
            kind = r.get('row_type') or 'rate'
            if r.get('research_confidence') == 'Low' or kind == 'flag':
                kind = 'open_question'
            fl = flags_of(r, cfg)
            note = ''
            nb = r.get('note_before_date')
            if nb and as_on < nb:
                note = r.get('note_before_text') or ''
            lines.append(dict(key='%s v%s' % (rid, r['version']), rid=rid, ver=r['version'], stage=r['stage'], kind=kind, topic=r.get('topic') or rid,
                              rate=('' if kind == 'open_question' else (r.get('rate_or_basis') or '')),
                              treatment=r.get('treatment') or '', flags=fl, citation=r.get('citation') or '',
                              source_url=r.get('source_url') or '', public=r.get('caveat_public') or '',
                              itc=r.get('itc_flag') or '', itc_note=r.get('itc_note') or '', depends=r.get('depends_on') or '', note=note,
                              split=len(hit) > 1, status=r.get('status'), conf=r.get('research_confidence'),
                              who=r.get('who_pays'), raw=r))
    flagged = {r['rule_id']: r['open_issue_flag'] for r in rows if usable(r) and r.get('open_issue_flag')}
    for l in lines:
        for dep in [x.strip() for x in (l.get('depends') or '').split(',') if x.strip()]:
            if dep in flagged and l['kind'] != 'not_modelled':
                l['flags'] = (l['flags'] + ' | ' if l['flags'] else '') + 'Depends on %s: %s' % (dep, flagged[dep])
    for l in lines:
        l['headline'] = ('Credit: ' + l['itc'] if l['kind'] == 'itc' else 'Open question' if l['kind'] == 'open_question' else l['rate'])
    lines.sort(key=lambda l: (STAGES.index(l['stage']) if l['stage'] in STAGES else 9, l['key']))
    return dict(lines=lines, banners=banners)


def run_ranges(rows, prof, cfg=CFG):
    missing = [k for k in cfg['range_inputs'] if prof.get(k) in (None, '')]
    if not missing:
        out = run(rows, prof, cfg)
        out.update(ranges={}, questions=[], ask_only=['project_cost'] if prof.get('project_cost') in (None, '') else [])
        return out
    scen = []
    for combo in itertools.product(*[cfg['domains'][k] for k in missing]):
        p = dict(prof)
        p.update(dict(zip(missing, combo)))
        scen.append((dict(zip(missing, combo)), run(rows, p, cfg)))
    keysets = [{l['key'] for l in s['lines']} for _, s in scen]
    common = set.intersection(*keysets)
    base = scen[0][1]
    lines = [l for l in base['lines'] if l['key'] in common]
    ranges = {}
    for combo, s in scen:
        for l in s['lines']:
            if l['key'] not in common:
                e = ranges.setdefault(l['key'], dict(line=l, when={k: set() for k in missing}))
                for k, v in combo.items():
                    e['when'][k].add(v)
    return dict(lines=lines, banners=base['banners'], ranges=ranges, questions=missing, ask_only=['project_cost'] if prof.get('project_cost') in (None, '') else [])
