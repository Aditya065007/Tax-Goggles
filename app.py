import csv, io, json, os, datetime as dt
import pandas as pd
import streamlit as st
import engine as E
import ai

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS, CFG = E.load_csv(os.path.join(HERE, 'rules.csv'))
CFG['today'] = dt.date.today()
SA, RR, MX = E.DOMAINS['project_type']
LABEL = {'Sell before CC': 'Sell before completion', 'Sell after CC': 'Sell after completion', 'Lease': 'Let out',
         'Sell developed plots': 'Sell developed plots', 'Own use (not sold or let)': 'Own use (not sold or let)'}
STAGE_NAMES = {'General': 'General', 'Land': 'Land', 'Construction': 'Construction', 'ITC': 'Input tax credit', 'Leasing': 'Leasing', 'Sale': 'Sale'}
NAV = ['1 Describe', '2 Confirm', '3 Roadmap', '4 Compare', '5 Review and export']
EXAMPLE = ("Standalone commercial mall in Gurugram, Haryana. Land comes from a landowner under a joint development agreement where the landowner "
           "gets an area share. Agreement signed in March 2025. We plan to sell offices and shops before completion. Built by our company, "
           "with an outside main contractor.")
STATES = ai.STATES + ['Other']
S = st.session_state
st.set_page_config(page_title='Tax Goggles', page_icon='🥽', layout='wide')


def _key():
    k = os.environ.get('GROQ_API_KEY')
    if k:
        return k
    try:
        return st.secrets.get('GROQ_API_KEY')   # Streamlit Community Cloud secrets
    except Exception:
        return None


KEY = _key() or None


def new_prof():
    return dict(project_type=None, land_route=None, exits=[], exit_open=False, state='Haryana', entity_type='Company', cost=0.0,
                features=[], supplier_state=None, as_on=dt.date.today(), dates={})


S.setdefault('nav', NAV[0])
S.setdefault('text', '')
S.setdefault('versions', [dict(name='V1', prof=new_prof())])
S.setdefault('cur', 0)
S.setdefault('extract_info', None)
S.setdefault('review', {})


def prof():
    return S['versions'][S['cur']]['prof']


def goto(n):
    S['nav'] = n


def eng(p):
    ex = set(p['exits']) if (p['exits'] and not p['exit_open']) else None
    return dict(project_type=p['project_type'], state=p['state'], entity_type=p['entity_type'], land_route=p['land_route'],
                exit_type=ex, as_on=p['as_on'], dates=dict(p['dates']), features=tuple(p['features']),
                supplier_state=p['supplier_state'], project_cost=(p['cost'] or None))


def run(p):
    e = eng(p)
    e['features'] = tuple(e['features'])
    res = E.run_ranges(ROWS, e, CFG)
    return res


def reset_widgets():
    for k in [k for k in S if k.startswith('w_')]:
        del S[k]


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.title('Tax Goggles')
    st.caption('GST roadmap for commercial real estate')
    st.radio('Screen', NAV, key='nav')
    st.caption('Version: **%s**' % S['versions'][S['cur']]['name'])
    st.caption('Rules checked up to %s.' % CFG['rules_checked_on'])
    st.caption('AI steps: ' + ('Groq key found.' if KEY else 'no Groq key set, keyword reader and rule text are used.'))
    if KEY:
        with st.expander('Check the Groq connection'):
            if st.button('Test now', key='w_ping'):
                ok, msg = ai.ping(KEY)
                (st.success if ok else st.error)(msg)
    st.caption('Tax Goggles is a decision aid. Verify with a CA before relying on any line.')


def chips(flags):
    out = []
    for f in [x.strip() for x in (flags or '').split(' | ') if x.strip()]:
        bg = '#FEF3C7' if f.startswith((E.VERIFY, 'LOW')) else '#FDE2E2' if f.startswith(('Contested', 'Retrospective', 'Depends')) else '#E8EEF5'
        fg = '#7A3E00' if bg == '#FEF3C7' else '#8A1C1C' if bg == '#FDE2E2' else '#1B2A41'
        out.append('<span style="background:%s;color:%s;padding:2px 9px;border-radius:99px;font-size:12px;font-weight:600;margin-right:6px">%s</span>' % (bg, fg, f))
    return ''.join(out)


# ------------------------------------------------------------------ 1 describe
def do_extract():
    S['extract_warn'] = not S['text'].strip()
    if S['extract_warn']:
        return
    f, src, note = ai.extract(S['text'], KEY)
    p = prof()
    p['project_type'], p['land_route'], p['exits'] = f['project_type'], f['land_route'], f['exits']
    p['exit_open'] = False
    if f['state']: p['state'] = f['state']
    if f['entity_type']: p['entity_type'] = f['entity_type']
    p['features'] = f['features']
    S['extract_info'] = (src, note)
    reset_widgets()
    goto(NAV[1])


def screen1():
    st.header('Describe the project')
    st.write('Write it the way you would brief a colleague. Tax Goggles reads out the facts, and you confirm them on the next screen.')
    st.text_area('Project description', key='text', height=220)
    c1, c2, _ = st.columns([1, 1, 3])
    c2.button('Use an example', on_click=lambda: S.update(text=EXAMPLE))
    c1.button('Extract the facts', type='primary', on_click=do_extract)
    if S.get('extract_warn'):
        st.warning('Type or paste a project description first.')
    st.caption('Nothing is saved until you export.')


# ------------------------------------------------------------------ 2 confirm
def need(msg):
    st.markdown('<div style="background:#FEF3C7;color:#7A3E00;padding:6px 10px;border-radius:6px;font-size:13px">%s</div>' % msg, unsafe_allow_html=True)


def screen2():
    p = prof()
    st.header('Confirm what was understood')
    if S['extract_info']:
        st.caption('Read by: **%s**. %s' % S['extract_info'])
    for k, v in (('w_pt', p['project_type']), ('w_lr', p['land_route'])):
        S.setdefault(k, v or 'Not sure yet')
    S.setdefault('w_ex', list(p['exits']))
    S.setdefault('w_exopen', p['exit_open'])
    S.setdefault('w_state', p['state']); S.setdefault('w_ent', p['entity_type']); S.setdefault('w_cost', float(p['cost'] or 0))
    S.setdefault('w_fsi', 'premium_fsi' in p['features']); S.setdefault('w_tdr', 'tdr_purchase' in p['features'])
    S.setdefault('w_old', 'old_rate_option' in p['features']); S.setdefault('w_adv', 'advance_before_cc' in p['features'])
    S.setdefault('w_sup', p['supplier_state'] or 'Same as project State'); S.setdefault('w_ason', p['as_on'])
    a, b = st.columns(2)
    a.selectbox('Project type', ['Not sure yet'] + E.DOMAINS['project_type'], key='w_pt',
                help='Commercial units in a residential project means the commercial carpet area is 15% or less.')
    if S['w_pt'] == 'Not sure yet': a.markdown('<div></div>', unsafe_allow_html=True); need('Needed. Screen 3 shows a range for each project type until you choose.')
    b.selectbox('Land route', ['Not sure yet'] + E.DOMAINS['land_route'], key='w_lr')
    if S['w_lr'] == 'Not sure yet': need('Needed. Screen 3 shows a range for each land route until you choose.')
    st.multiselect('Exit: what happens to the space', E.DOMAINS['exit_type'], key='w_ex', format_func=lambda x: LABEL[x])
    st.checkbox('I have not decided the exit yet', key='w_exopen')
    if S['w_exopen'] or not S['w_ex']: need('Needed. Screen 3 shows the outcome for each exit until you choose.')
    c, d, e = st.columns(3)
    c.selectbox('State of the project', STATES, key='w_state')
    d.selectbox('Entity', ai.ENTITIES + ['Other'], key='w_ent', help='Informational: no rule in the table depends on it.')
    e.number_input('Project cost (₹ crore), optional', min_value=0.0, step=10.0, key='w_cost', help='Asked for, never used to build a range.')
    st.subheader('Things that change the rules')
    f1, f2 = st.columns(2)
    f1.checkbox('Premium or additional FSI is bought from a municipal corporation', key='w_fsi')
    f1.checkbox('TDR or FSI is bought from a private seller', key='w_tdr')
    f2.checkbox('Ongoing residential project that opted for the old rates', key='w_old', disabled=S['w_pt'] != RR)
    f2.checkbox('Some units sold after completion had an instalment taken earlier', key='w_adv', disabled='Sell after CC' not in S['w_ex'])
    st.selectbox('Developer is registered in', ['Same as project State'] + STATES, key='w_sup')
    st.subheader('Dates')
    st.date_input('As on date', key='w_ason')
    with st.expander('Different date for a type of rule (optional)'):
        st.caption('Cement can be bought across a rate change, and a JDA can predate the current rules. Give a date or a start and end.')
        dates = {}
        for k, lab, rng in (('transfer_date', 'JDA or lease date', False), ('supply_date', 'Supply (invoice) dates', True),
                            ('booking_date', 'Booking or receipt dates', True), ('completion_date', 'Completion certificate or first occupation', False)):
            on = st.checkbox('Set: ' + lab, key='w_on_' + k)
            if on:
                if rng:
                    r = st.date_input(lab, value=(dt.date.today(), dt.date.today()), key='w_dv_' + k)
                    r = tuple(r) if isinstance(r, (list, tuple)) else (r,)
                    dates[k] = (r[0], r[-1]) if len(r) else dt.date.today()
                    if r and r[0] == r[-1]: dates[k] = r[0]
                else:
                    dates[k] = st.date_input(lab, key='w_dv_' + k)
    p.update(project_type=None if S['w_pt'] == 'Not sure yet' else S['w_pt'], land_route=None if S['w_lr'] == 'Not sure yet' else S['w_lr'],
             exits=list(S['w_ex']), exit_open=bool(S['w_exopen']), state=S['w_state'], entity_type=S['w_ent'], cost=S['w_cost'],
             features=[f for f, k in (('premium_fsi', 'w_fsi'), ('tdr_purchase', 'w_tdr'), ('old_rate_option', 'w_old'), ('advance_before_cc', 'w_adv')) if S.get(k)],
             supplier_state=None if S['w_sup'] == 'Same as project State' else S['w_sup'], as_on=S['w_ason'], dates=dates)
    if p['cost'] == 0: st.caption('Project cost is blank: it is asked for, and no range is shown for it.')
    st.button('Build roadmap', type='primary', on_click=goto, args=(NAV[2],))


# ------------------------------------------------------------------ 3 roadmap
def version_bar():
    names = [v['name'] for v in S['versions']]
    c1, c2, c3 = st.columns([3, 2, 2])
    S.setdefault('w_vers', names[S['cur']])
    if S['w_vers'] not in names: S['w_vers'] = names[S['cur']]
    idx = c1.radio('Versions', names, horizontal=True, key='w_vers')
    S['cur'] = names.index(idx)
    nm = c2.text_input('Name for a new version', value='V%d' % (len(names) + 1), key='w_newname')
    c3.button('Save a copy as a new version', on_click=save_copy)


def save_copy():
    import copy
    n = len(S['versions'])
    S['versions'].append(dict(name=S.get('w_newname') or 'V%d' % (n + 1), prof=copy.deepcopy(prof())))
    S['cur'] = n
    S['w_vers'] = S['versions'][n]['name']
    reset_widgets()
    goto(NAV[1])


def explanation(l):
    ck = (l['key'], l['status'], bool(KEY))
    cache = S.setdefault('expl', {})
    if ck not in cache:
        cache[ck] = ai.explain(l, KEY)
    return cache[ck]


def render_line(l, assumption=None):
    title = '%s  ·  %s' % (l['key'], l['topic'])
    with st.container(border=True):
        if l['kind'] == 'not_modelled':
            st.markdown('**%s**  \n<span style="color:#6B7280">%s</span>' % (title, l['rate']), unsafe_allow_html=True)
            return
        st.markdown('**%s**' % title)
        st.markdown('### %s' % l['headline'] if l['kind'] != 'open_question' else '**Open question**')
        if assumption: need(assumption)
        st.markdown(chips(l['flags']), unsafe_allow_html=True)
        if l.get('note'): st.info(l['note'])
        if l['public']: st.caption(l['public'])
        with st.expander('Why, and where it comes from'):
            txt, src = explanation(l)
            st.write(txt)
            st.caption(src)
            if l['itc_note']: st.caption('Credit: ' + l['itc_note'])
            st.markdown('Citation: %s  \n[Source](%s)' % (l['citation'], l['source_url']))


def screen3():
    st.header('GST roadmap')
    version_bar()
    p = prof()
    res = run(p)
    for b in res['banners']:
        st.warning(b)
    if res['questions']:
        st.info('Missing: ' + ', '.join(q.replace('_', ' ') for q in res['questions']) + '. Lines that depend on the answer are shown below as assumptions.')
    if res.get('ask_only'):
        st.caption('Project cost is blank. It is asked for, but no range is shown because it has no small set of values.')
    stages = [s for s in E.STAGES if any(l['stage'] == s for l in res['lines']) or any(v['line']['stage'] == s for v in res['ranges'].values())]
    for s in stages:
        st.subheader(STAGE_NAMES[s])
        for l in [x for x in res['lines'] if x['stage'] == s]:
            render_line(l)
        for k, v in res['ranges'].items():
            if v['line']['stage'] == s:
                when = '; '.join('%s: %s' % (a.replace('_', ' '), ', '.join(LABEL.get(x, x) for x in sorted(b))) for a, b in v['when'].items())
                render_line(v['line'], assumption='Assumption. Applies if %s.' % when)
    c1, c2 = st.columns([1, 4])
    c1.button('Compare versions', on_click=goto, args=(NAV[3],))
    c2.button('Review the lines', type='primary', on_click=goto, args=(NAV[4],))


# ------------------------------------------------------------------ 4 compare
def screen4():
    st.header('Compare versions')
    names = [v['name'] for v in S['versions']]
    if len(names) < 2:
        st.info('Save a copy of your inputs as a second version on the Roadmap screen, change one input, then compare.')
        return
    c1, c2 = st.columns(2)
    a = c1.selectbox('Version A', names, index=0, key='w_cmpa')
    b = c2.selectbox('Version B', names, index=min(1, len(names) - 1), key='w_cmpb')
    ra, rb = run(S['versions'][names.index(a)]['prof']), run(S['versions'][names.index(b)]['prof'])

    def table(res):
        t = {l['key']: (l['stage'], l['topic'], l['headline'], l['flags']) for l in res['lines'] if l['kind'] != 'not_modelled'}
        for k, v in res['ranges'].items():
            t[k] = (v['line']['stage'], v['line']['topic'], 'Assumption: ' + v['line']['headline'], v['line']['flags'])
        return t
    ta, tb = table(ra), table(rb)
    out = []
    for k in sorted(set(ta) | set(tb), key=lambda x: (E.STAGES.index((ta.get(x) or tb.get(x))[0]), x)):
        x, y = ta.get(k), tb.get(k)
        same = x == y
        out.append({'Stage': (x or y)[0], 'Rule': k, 'Topic': (x or y)[1], a: (x[2] if x else 'not shown'), b: (y[2] if y else 'not shown'),
                    'Result': 'Same' if same else 'Different'})
    df = pd.DataFrame(out)
    nd = int((df['Result'] == 'Different').sum())
    st.markdown('**%d of %d lines differ.** A version is a re-run of the rule engine with one input changed, so each difference points to a rule record.' % (nd, len(df)))
    only = st.checkbox('Show only the differences', value=True, key='w_onlydiff')
    st.dataframe(df[df['Result'] == 'Different'] if only else df, width='stretch', hide_index=True)


# ------------------------------------------------------------------ 5 review and export
def screen5():
    st.header('Review each line')
    v = S['versions'][S['cur']]
    res = run(v['prof'])
    lines = [l for l in res['lines'] if l['kind'] != 'not_modelled'] + [dict(x['line'], assumption=True) for x in res['ranges'].values()]
    if not lines:
        st.info('Build a roadmap first.')
        return
    st.write('Accept, edit or reject every line. Lines with an open issue need a note. Version: **%s**' % v['name'])
    rv = S['review'].setdefault(v['name'], {})
    blocked = []
    for l in lines:
        k = l['key']
        r = rv.setdefault(k, dict(decision='Accept', note='', edit=''))
        with st.container(border=True):
            st.markdown('**%s · %s**  ·  %s' % (k, l['topic'], 'Open question' if l['kind'] == 'open_question' else l['headline']))
            st.markdown(chips(l['flags']), unsafe_allow_html=True)
            c1, c2 = st.columns([1, 2])
            r['decision'] = c1.radio('Decision', ['Accept', 'Edit', 'Reject'], index=['Accept', 'Edit', 'Reject'].index(r['decision']), horizontal=True, key='rv_d_%s_%s' % (v['name'], k))
            r['note'] = c2.text_input('Note', value=r['note'], key='rv_n_%s_%s' % (v['name'], k))
            if r['decision'] == 'Edit':
                r['edit'] = st.text_area('Your wording', value=r['edit'] or l['headline'], key='rv_e_%s_%s' % (v['name'], k))
            issue = l['kind'] == 'open_question' or 'Contested' in l['flags'] or 'Retrospective' in l['flags'] or l.get('assumption')
            if issue and r['decision'] == 'Accept' and not r['note'].strip():
                blocked.append(k)
                need('Add a note before accepting this line, because it carries an open issue or an assumption.')
    n_acc = sum(1 for r in rv.values() if r['decision'] == 'Accept')
    st.markdown('**%d** accepted, **%d** to resolve' % (n_acc, len(blocked)))
    md = export_md(v, res, lines, rv)
    csv_data = export_csv(v, lines, rv)
    c1, c2 = st.columns(2)
    c1.download_button('Export for developer (Markdown)', md, file_name='tax_goggles_%s.md' % v['name'], disabled=bool(blocked), type='primary')
    c2.download_button('Export lines (CSV)', csv_data, file_name='tax_goggles_%s.csv' % v['name'], disabled=bool(blocked))
    if blocked: st.caption('Export is available once every flagged line has a note or is rejected.')


def export_md(v, res, lines, rv):
    p = v['prof']
    o = ['# Tax Goggles: GST roadmap (%s)' % v['name'], '',
         'As on %s. Rules checked up to %s.' % (p['as_on'], CFG['rules_checked_on']), '',
         '| Input | Value |', '|---|---|', '| Project type | %s |' % (p['project_type'] or 'not given'), '| Land route | %s |' % (p['land_route'] or 'not given'),
         '| Exit | %s |' % (', '.join(LABEL[x] for x in p['exits']) or 'not given'), '| State | %s |' % p['state'], '']
    for b in res['banners']: o.append('> ' + b)
    for s in E.STAGES:
        ls = [l for l in lines if l['stage'] == s]
        if not ls: continue
        o += ['', '## ' + STAGE_NAMES[s]]
        for l in ls:
            r = rv.get(l['key'], {})
            if r.get('decision') == 'Reject': o.append('- ~~%s~~ (rejected). %s' % (l['key'], r.get('note', ''))); continue
            head = r['edit'] if r.get('decision') == 'Edit' and r.get('edit') else ('Open question' if l['kind'] == 'open_question' else l['headline'])
            o.append('- **%s %s**: %s%s' % (l['key'], l['topic'], head, ' (assumption)' if l.get('assumption') else ''))
            if l['flags']: o.append('  - Flags: %s' % l['flags'])
            if r.get('note'): o.append('  - Note: %s' % r['note'])
            o.append('  - Citation: %s. %s' % (l['citation'], l['source_url']))
    o += ['', '---', 'Tax Goggles is a decision aid. Verify with a CA before relying on any line.']
    return '\n'.join(o)


def export_csv(v, lines, rv):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['version', 'stage', 'rule', 'topic', 'result', 'flags', 'decision', 'note', 'citation', 'source_url'])
    for l in lines:
        r = rv.get(l['key'], {})
        w.writerow([v['name'], l['stage'], l['key'], l['topic'], 'Open question' if l['kind'] == 'open_question' else l['headline'], l['flags'],
                    r.get('decision', ''), r.get('note', ''), l['citation'], l['source_url']])
    return buf.getvalue()


{NAV[0]: screen1, NAV[1]: screen2, NAV[2]: screen3, NAV[3]: screen4, NAV[4]: screen5}[S['nav']]()
