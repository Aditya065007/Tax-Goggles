# Tax Goggles app

GST roadmap for commercial real estate. A consultant describes a project, confirms the facts, and gets a stage-wise roadmap from a rule table. The table picks every rate and citation; AI only reads the description and words the explanation.

## Run
```
pip install -r requirements.txt
export GROQ_API_KEY=...        # optional; without it the app uses a keyword reader and the rule's own text
streamlit run app.py
```

## Files
- `app.py` five screens: Describe, Confirm, Roadmap (with versions), Compare, Review and export
- `engine.py` the rule engine (matching, dates, ranges, flags)
- `ai.py` the two AI steps, each with a fallback and a validator
- `rules.csv` the rule table the app reads (re-create it with `python export_csv.py tax_goggles_rule_table_v3.xlsx`)
- `usecases.py`, `run_suite.py` 60 scenarios, a 6,336-combination sweep and a table lint: `python run_suite.py tax_goggles_rule_table_v3.xlsx`
- `tests/test_app.py` headless tests of every screen: `python tests/test_app.py`

## Rules to keep
1. Edit the workbook, then run `export_csv.py` and `run_suite.py`. Do not edit `rules.csv` by hand.
2. Every roadmap line carries UNVERIFIED until a row is Verified with an excerpt, a person and a primary source.
3. The AI never sees `research_notes`. Its wording is rejected if it adds a number or a legal reference that is not in the rule's text.
