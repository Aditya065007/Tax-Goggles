"""Headless tests: python -m pytest tests  (or python tests/test_app.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from streamlit.testing.v1 import AppTest
APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app.py')
EXAMPLE_BTN, EXTRACT_BTN = 'Use an example', 'Extract the facts'


def btn(at, label):
    return [b for b in at.button if b.label == label][0]


def text(at):
    return ' '.join(m.value for m in at.markdown) + ' ' + ' '.join(c.value for c in at.caption) + ' ' + ' '.join(w.value for w in at.warning) + ' ' + ' '.join(i.value for i in at.info)


def keys(at):
    import re
    return set(re.findall(r'\*\*([A-Z]+-\d+ v\d)', ' '.join(m.value for m in at.markdown)))


def fresh():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, at.exception
    return at


def to_roadmap(at):
    btn(at, EXAMPLE_BTN).click().run()
    btn(at, EXTRACT_BTN).click().run()
    assert at.session_state['nav'] == '2 Confirm'
    btn(at, 'Build roadmap').click().run()
    assert at.session_state['nav'] == '3 Roadmap', at.session_state['nav']
    assert not at.exception, at.exception
    return at


def test_example_flow():
    at = fresh()
    btn(at, EXAMPLE_BTN).click().run()
    btn(at, EXTRACT_BTN).click().run()
    sel = {s.key: s.value for s in at.selectbox}
    assert sel['w_pt'].startswith('Commercial standalone'), sel
    assert sel['w_lr'] == 'JDA area-share', sel
    assert at.multiselect(key='w_ex').value == ['Sell before CC']
    assert sel['w_state'] == 'Haryana'
    to = btn(at, 'Build roadmap').click().run()
    t = text(to)
    for must in ('LAND-02 v2', 'LAND-03', 'CONS-01', 'ITC-01', 'SALE-01', 'SALE-04', 'UNVERIFIED', 'Contested'):
        assert must in t, must
    for no in ('LAND-01 ·', 'LAND-05', 'SALE-02', 'LEASE-01'):
        assert no not in t, no


def test_missing_exit_shows_range():
    at = to_roadmap(fresh())
    at.session_state['nav'] = '2 Confirm'; at.run()
    at.checkbox(key='w_exopen').check().run()
    btn(at, 'Build roadmap').click().run()
    t = text(at)
    assert 'Assumption' in t and 'Missing: exit' in t, t[:400]
    assert 'LEASE-01' in t and 'SALE-03' in t


def test_missing_land_route_and_cost_blank():
    at = to_roadmap(fresh())
    at.session_state['nav'] = '2 Confirm'; at.run()
    at.selectbox(key='w_lr').select('Not sure yet').run()
    btn(at, 'Build roadmap').click().run()
    t = text(at)
    assert 'Missing: land route' in t and 'LAND-05' in t and 'Project cost is blank' in t


def test_versions_and_compare():
    at = to_roadmap(fresh())
    btn(at, 'Save a copy as a new version').click().run()
    assert at.session_state['nav'] == '2 Confirm' and len(at.session_state['versions']) == 2
    at.selectbox(key='w_lr').select('Outright purchase').run()
    btn(at, 'Build roadmap').click().run()
    at.session_state['nav'] = '4 Compare'; at.run()
    assert not at.exception, at.exception
    t = text(at)
    assert 'lines differ' in t, t[-300:]
    df = at.dataframe[0].value
    diff = set(df['Rule'])
    assert 'LAND-01 v1' in diff and 'LAND-02 v2' in diff and 'LAND-03 v1' in diff, diff


def test_review_needs_notes():
    at = to_roadmap(fresh())
    at.session_state['nav'] = '5 Review and export'; at.run()
    assert not at.exception, at.exception
    assert 'Add a note before accepting' in text(at)
    dl = [b for b in at.get('download_button')]
    assert dl and all(d.proto.disabled for d in dl)


def test_rreP_and_plots_no_crash():
    at = fresh()
    at.session_state['text'] = 'Residential township, 10% of carpet area is commercial. Land bought outright in Gujarat. Selling before completion.'
    at.run()
    btn(at, EXTRACT_BTN).click().run()
    assert at.selectbox(key='w_pt').value.startswith('Commercial units in residential'), at.selectbox(key='w_pt').value
    btn(at, 'Build roadmap').click().run()
    k = keys(at)
    assert {'SALE-02 v1', 'CONS-03 v1', 'CONS-01 v1'} <= k and 'ITC-01 v1' not in k and 'SALE-01 v1' not in k, k
    assert not at.exception


def test_split_dates():
    import datetime as dt
    at = to_roadmap(fresh())
    at.session_state['nav'] = '2 Confirm'; at.run()
    at.checkbox(key='w_on_supply_date').check().run()
    at.date_input(key='w_dv_supply_date').set_value((dt.date(2025, 6, 1), dt.date(2026, 6, 1))).run()
    btn(at, 'Build roadmap').click().run()
    k = keys(at)
    assert 'CONS-02 v1' in k and 'CONS-02 v2' in k, k


def test_export_enabled_after_notes():
    at = to_roadmap(fresh())
    at.session_state['nav'] = '5 Review and export'; at.run()
    for ti in at.text_input:
        if ti.key.startswith('rv_n_'):
            ti.set_value('checked').run()
    dl = list(at.get('download_button'))
    assert dl and not any(d.proto.disabled for d in dl), [d.proto.disabled for d in dl]


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_'):
            try:
                fn(); print('PASS', name)
            except Exception as e:
                print('FAIL', name, type(e).__name__, str(e)[:300])
