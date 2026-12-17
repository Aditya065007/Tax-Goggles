"""Export the Rules sheet to rules.csv for the app. Re-run after every edit to the workbook.
Usage: python export_csv.py tax_goggles_rule_table_v3.xlsx"""
import csv, sys, datetime as dt
import engine as E

HD = ['rule_id', 'version', 'supersedes', 'stage', 'topic', 'project_type', 'state', 'entity_type', 'land_route', 'exit_type',
      'effective_from', 'effective_to', 'date_basis', 'row_type', 'treatment', 'rate_or_basis', 'itc_flag', 'itc_note', 'who_pays',
      'citation', 'source_url', 'source_type', 'source_excerpt', 'verified_by', 'verified_on', 'research_confidence', 'status',
      'open_issue_flag', 'depends_on', 'applies_if_feature', 'caveat_public', 'note_before_date', 'note_before_text', 'last_checked']


def export(xlsx, out='rules.csv'):
    rows, cfg = E.load(xlsx)
    n = 0
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(HD)
        for r in rows:
            if r.get('status') not in ('Researched', 'Verified'):
                continue   # Draft rows never reach the app
            w.writerow([(v.isoformat() if isinstance(v, (dt.date, dt.datetime)) else ('' if v is None else v)) for v in (r.get(h) for h in HD)])
            n += 1
    return n


if __name__ == '__main__':
    print(export(sys.argv[1] if len(sys.argv) > 1 else 'tax_goggles_rule_table_v3.xlsx'), 'rows written to rules.csv')
