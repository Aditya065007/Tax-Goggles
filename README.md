# Tax Goggles

**See the full tax picture of a commercial property project before the money is spent.**

Tax Goggles is a planning tool for real estate consultants and advisors who help clients invest in commercial property: malls, office buildings, business parks, and projects that mix shops and homes.

You describe a project in plain words. Tax Goggles gives you a step-by-step view of the tax that applies at each stage, shows where every answer comes from, and tells you honestly where something is uncertain or still being argued in court.

---

## Who it is for

- **Real estate consultants and advisors** planning an investment for a client. This is the main user.
- **The client's finance head or project lead,** who receives the final document and needs to know what the project will really cost in tax.
- **Chartered accountants and tax advisors** who want a fast first draft before they do their own checks.

## The problem it solves

Tax on a commercial property project is not one number. It changes at every stage: getting the land, building, claiming back tax paid on costs, renting out, and selling. Each stage has its own rules, spread across many government notices and court decisions, and the rules keep changing.

For example, in the last two years the tax on cement was cut from 28% to 18%, a rule blocking tax refunds on rented-out buildings was made to apply to past years as well, and the Supreme Court refused to reopen a ruling on transferring existing long leases of industrial plots.

Today, advisors piece all of this together by hand. Clients often discover the full tax bill only after the money is committed. Tax Goggles does the piecing together in a few minutes.

## What Tax Goggles does, in one minute

1. You describe the project in your own words.
2. Tax Goggles reads your description and fills in the key facts. You correct anything it got wrong.
3. It builds a roadmap from land to sale. Every line shows the tax treatment, where it comes from, and whether it is certain.
4. You can try different versions of the same project and see exactly what changes.
5. You review each line, add your own notes, and export a document for the client.

## What makes it different from a chatbot

A chatbot writes answers that sound right. Tax Goggles does not write the tax answers at all.

- **A checked rulebook gives every answer.** The AI never picks a rate or a source.
- **The same project always gets the same answer.** Nothing changes from one try to the next.
- **Every line shows its source,** with a link, so you can check it yourself.
- **It shows its doubts.** Disputed points are marked, and unsettled questions are shown as open questions, never as a made-up number.

---

## Product demo: a project from start to finish

Imagine a client wants to build a shopping mall in Gurugram. The land belongs to someone else, and the client will share the built space with the landowner. The client plans to sell the shops and offices before the building is finished.

### Screen 1: Describe the project
You type, in normal sentences:

> *Standalone commercial mall in Gurugram, Haryana. Land comes from a landowner under a joint development agreement where the landowner gets an area share. Agreement signed in March 2025. We plan to sell offices and shops before completion. Built by our company, with an outside main contractor.*

You click **Extract the facts**.

### Screen 2: Confirm what was understood
Tax Goggles shows what it picked out of your description: the kind of project, how the land was obtained, what will happen to the space, and the state. You change anything it got wrong.

If something is missing, the box turns amber and says what is needed. You do not have to answer straight away. The roadmap will show what happens under each possible answer.

You can also tick a few special situations, such as buying extra building rights from the city, or entering different dates for different costs.

### Screen 3: The roadmap
This is the heart of the product. Lines appear in order, from land to sale. For the mall above you would see:

- **Land:** the developer pays 18% on the value of the building rights handed over by the landowner. This line is marked as disputed, because the Supreme Court has paused action on this point. Another line covers the built space handed back to the landowner.
- **Construction:** the contractor charges 18%, and cement is also taxed at 18%.
- **Tax refunds on costs:** the developer can claim back tax paid on costs.
- **Sale:** tax is charged on two-thirds of the selling price at 18%. That works out to 12% of the full price.

Each line has a **"Why, and where it comes from"** section with a plain explanation, the source name and a link.

### What if you do not know everything yet?
Suppose the client has not decided whether to sell or rent the space. Leave that answer open. Tax Goggles shows what applies under each choice, clearly labelled **Assumption**. The moment you choose, those assumptions disappear and one answer remains.

### Screen 4: Compare versions
Save a copy of your inputs as a second version, change one thing (say, buy the land outright instead of using a joint agreement), and open **Compare**. You see which lines changed and which stayed the same. Because only one input changed, every difference has a clear cause. This is the quickest way to show a client how a decision changes their tax.

### Screen 5: Review and export
You go line by line: **accept**, **edit** or **reject**, and add a note. Any line that carries an open issue needs a note before you can export. Then you download:

- a **ready-to-share document** for the client, with the flags, notes and sources included, and
- a **spreadsheet** of all the lines.

---

## How to read what you see

| What you see | What it means |
|---|---|
| **Kindly Verify Manually** | No person has signed off on the source for this rule yet. Check the source link before relying on it. Right now every rule carries this label. |
| **Contested** | The tax treatment is being argued in court or the law is unclear. The usual position is shown, with a warning. |
| **Retrospective law** | The law was changed to apply to past years as well. |
| **Depends on …** | This line relies on another rule that is itself disputed. |
| **Low confidence / Open question** | The research could not settle this point. You see a question, not a rate, so nobody mistakes a guess for an answer. |
| **Assumption** | This line applies only if a missing answer turns out a certain way. |
| **Not modelled for this date** | The rulebook has nothing for the date you entered. |
| **Rules checked up to …** | The rulebook has not been updated after this date. Later changes are not reflected. |

---

## What it covers, and what it does not

**Covered**
- Commercial projects, mixed shop-and-home projects, and shops or offices inside a residential project.
- Land that is bought, already owned, shared under a joint development agreement (by area or by revenue), taken on a long lease, or taken over from an earlier lease holder.
- Selling before completion, selling after completion, renting out, selling plots, keeping the building for your own use, or a mix.
- Building rights bought separately, extra building rights bought from the city, deposits and maintenance charges on rented space, and sales across state lines.

**Not covered yet**
- Residential-only projects and affordable housing.
- Tenants in special economic zones.
- Refunds after cancellations, advance payments, and tax on some other services such as transport or legal fees.
- Stamp duty and other state charges.

**Please remember:** Tax Goggles is a decision aid. It is not tax advice. A qualified adviser must check any line before the client relies on it.

---

## How it works behind the scenes, in plain words

1. **A helper reads your description** and picks out the facts.
2. **A checked rulebook** holds 35 tax rules, each with its dates, its source and its confidence level.
3. **A matching engine** takes your facts and your dates, and picks the rules that apply. It is the only part that decides what you see.
4. **The screens** show the result, along with the doubts and the sources.
5. **The helper rewords** each rule in simpler language. If its wording adds a number or a legal reference that is not in the rule, the app throws its wording away and shows the rule's own text.

---

## The parts of this repository, one by one

### Groq: the reading assistant (`ai.py`)

- **What it is:** Groq is an outside AI service. `ai.py` is the file that talks to it.
- **Why it is here:** people describe projects in their own words, and nobody wants to fill in a long form.
- **How it is used:** it does two small jobs. It reads your description and picks out the facts, and it rewords a rule in plainer language.
- **Why it matters:** it saves typing and makes results easier to read.
- **Its strict limits:** it can never choose a rate, a source or a rule. It only chooses from the options the rulebook already has, so it cannot invent a category. Any wording that adds a new number or legal reference is rejected.
- **If it is not available:** the app still works. A simpler reader looks for key phrases, and each rule is shown in its own words. This is less flexible, so check the Confirm screen carefully. If the AI service has a problem, the Confirm screen tells you the exact reason, and the sidebar has a "Test now" button that checks the connection.
- **Without this part:** you would have to fill in a long form by hand, and the explanations would be harder to read.

### The rulebook (`rules.csv`)

- **What it is:** a spreadsheet of 35 tax rules for commercial property projects. Each rule says when it applies, what the treatment is, what dates it covers, where it comes from, how sure the research is, and what doubts remain.
- **Why it is here:** this is the only place tax answers come from. That is what makes the answers repeatable and checkable.
- **How it is used:** the app opens it when it starts, and the matching engine looks up rules from it.
- **Why it matters:** it is what stops the tool from guessing, which is the biggest risk in tax work.
- **Honest status:** the rules were researched with AI help against government notices and court reports, and rules checked up to 16 December 2026. None has yet been signed off by a person, which is why every line says **Kindly Verify Manually**.
- **Without this part:** the tool would have no tax knowledge at all.

### The rule workbook (`tax_goggles_rule_table_v3.xlsx`)

- **What it is:** the same rules in a fuller spreadsheet. It also holds the list of 34 sources, the disagreements found during research and how each was settled, a log of every fix, a to-do checklist, and the record of every test scenario.
- **Why it is here:** this is where people edit and check the rules. The app reads only the simpler `rules.csv`, which is made from this workbook.
- **How it is used:** a person edits a rule, pastes the sentence from the official source, and marks it as checked with their name and date.
- **Why it matters:** it is the working record. Anyone can see where each rule came from and what was decided.
- **Without this part:** there would be no trail showing why a rule says what it says.

### The matching engine (`engine.py`)

- **What it is:** the part that decides which rules apply to a project.
- **Why it is here:** someone has to match your facts and dates to the right rules, and that must be done by clear steps, not by AI guessing.
- **How it is used:** it takes the facts you confirmed, finds the matching rules, uses the right date for each rule, builds the "if you choose this" assumptions for missing answers, and attaches the warnings.
- **Why it matters:** it guarantees the same project always gets the same roadmap. It also catches things like a cost spread across a rate change, which a single date would get wrong.
- **Without this part:** there would be no roadmap, only a pile of rules.

### The screens (`app.py`, built with Streamlit)

- **What it is:** the five screens you see: Describe, Confirm, Roadmap, Compare, Review and export. Streamlit is the tool that turns this file into a working website.
- **Why it is here:** advisors need a simple page, not a spreadsheet.
- **How it is used:** it asks the engine for the roadmap, then shows it with the warnings, sources and your notes. It also builds the export files.
- **Why it matters:** it is what makes the product easy to use and easy to demonstrate.
- **Without this part:** the engine would work, but nobody could use it.

### The export tool (`export_csv.py`)

- **What it is:** a small script that turns the full workbook into the simple `rules.csv` the app reads.
- **Why it is here:** people edit the rich workbook, but the app needs a simple file. This keeps them in step.
- **How it is used:** run it every time the workbook changes. It leaves out any rule still marked as a draft.
- **Why it matters:** nobody has to edit `rules.csv` by hand, which prevents mistakes.
- **Without this part:** the app and the workbook could quietly drift apart.

### The test scenarios (`usecases.py` and `run_suite.py`)

- **What they are:** 60 realistic project situations, plus a sweep through more than 6,000 combinations of answers. They also check the rulebook itself for gaps, repeated rules and internal wording that should never reach a user.
- **Why they are here:** the first version of the rulebook passed only 19 of the 60 situations. Testing found missing rules for residential projects, wrong land costs, one date used for every rule, and warnings that did not travel to related lines.
- **How they are used:** after any change to the rulebook, run `run_suite.py`. It reports which situations pass or fail.
- **Why they matter:** they make sure a fix in one place does not break something elsewhere. They were also checked by deliberately breaking the rulebook in eight ways, and every break was caught.
- **Without this part:** a small edit could silently give wrong answers.

### The screen tests (`test_app.py`)

- **What it is:** an automatic check that uses the app like a person would: types a description, clicks through each screen, saves a version, compares, and tries to export.
- **Why it is here:** an app can break in small ways that only appear when you click around.
- **How it is used:** run it after changing the app. Each check prints PASS or FAIL.
- **Why it matters:** it already caught a real mistake during building. The app was changing the selected screen at the wrong moment.
- **Without this part:** you would find such problems only when a user reported them.

### The shopping list (`requirements.txt`)

- **What it is:** the list of add-on tools the app needs.
- **Why it is here:** a website host needs to know what to install before it can run the app.
- **How it is used:** the host reads it automatically when it builds the app.
- **Without this part:** the app would fail to start online.

### The secret keeper (`.gitignore` and `secrets.toml.example`)

- **What they are:** `.gitignore` tells GitHub never to upload private files. `secrets.toml.example` shows how to store the AI key, using a made-up key.
- **Why they are here:** a real key must never be published. Anyone who finds it can use your account.
- **How they are used:** the real key goes into your website host's private settings, never into this repository.
- **Without these parts:** a key could leak by accident.

### This guide (`README.md`)

- **What it is:** the page you are reading.
- **Why it is here:** so anyone, including clients and reviewers, can understand the product without reading any code.

---

## Try it yourself

Before you start, you need Python on your computer. An AI key is optional.

1. Download or clone this repository.
2. Install what the app needs: `pip install -r requirements.txt`
3. *(Optional)* Add your Groq AI key. On a computer, set it as `GROQ_API_KEY`. On Streamlit's website, paste `GROQ_API_KEY = "your-key"` into the Secrets box under Advanced settings.
4. Start the app: `streamlit run app.py`
5. Paste the demo description from above and click **Extract the facts**.

Never put your real key in a file that goes to GitHub.

## Keeping the rulebook up to date

Tax rules change, so the rulebook needs a routine.

1. Open the workbook and edit or add a rule.
2. For each rule, paste the sentence from the official source, add your name and the date, and mark it **Verified**. The *Kindly Verify Manually* label then disappears from that rule.
3. Run `python export_csv.py tax_goggles_rule_table_v3.xlsx` to refresh `rules.csv`.
4. Run `python run_suite.py tax_goggles_rule_table_v3.xlsx` and check nothing fails.
5. Upload the updated `rules.csv` and workbook. The live app updates itself.

Each rule has a review date: 30 days for disputed or low-confidence rules, 90 days for the rest. Overdue rules are flagged on screen.

**Things to watch:** a government group on the real estate sector, set up in November 2026; Supreme Court decisions on joint development agreements and the one-third land deduction; and new changes from the GST Council.

## Privacy

The app stores nothing on a server. Your versions and notes disappear when you refresh the page. If an AI key is set, your project description is sent to Groq so it can be read. Do not include client names or private details if that is a concern.

## Important notice

Tax Goggles is a decision aid and does not give legal or tax advice. The rulebook was researched with AI help, and no rule has yet been signed off by a person. Verify every line with a qualified chartered accountant before relying on it.
