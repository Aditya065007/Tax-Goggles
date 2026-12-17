"""The two AI steps. Both have a rule-based fallback, so the app works without a Groq key.
Step 1 reads the description into fields. Step 2 words a matched rule in plain language.
Neither step can choose a rate, a rule or a citation."""
import json, re, os
import engine as E

URL = 'https://api.groq.com/openai/v1/chat/completions'
DEFAULT_MODELS = ['llama-3.3-70b-versatile', 'llama-3.1-8b-instant', 'openai/gpt-oss-20b']   # tried in order if one is retired


def models():
    m = (os.environ.get('GROQ_MODEL') or '').strip()
    return ([m] if m else []) + DEFAULT_MODELS


class GroqError(Exception):
    def __init__(self, code, msg):
        super().__init__(code, msg)
        self.code, self.msg = code, msg

    def __str__(self):
        return 'Groq returned %s: %s' % (self.code, self.msg or 'no message')


STATES = ['Andhra Pradesh', 'Delhi', 'Gujarat', 'Haryana', 'Karnataka', 'Kerala', 'Maharashtra', 'Punjab', 'Rajasthan',
          'Tamil Nadu', 'Telangana', 'Uttar Pradesh', 'West Bengal']
ENTITIES = ['Company', 'LLP', 'Partnership']
FEATURES = ['premium_fsi', 'tdr_purchase', 'old_rate_option', 'advance_before_cc']
SA, RR, MX = E.DOMAINS['project_type']
EXTRACT_PROMPT = (
    "You extract facts from a real estate project description. Return JSON only with keys: project_type, land_route, exits, state, entity_type, features. "
    "project_type is one of %s or null. land_route is one of %s or null. exits is a list from %s (empty if unclear). "
    "state is an Indian State or null. entity_type is Company, LLP or Partnership or null. features is a list from %s. "
    "If a fact is not stated, use null or an empty list. Never guess." % (E.DOMAINS['project_type'], E.DOMAINS['land_route'], E.DOMAINS['exit_type'], FEATURES))


def _call(body, key):
    import requests
    r = requests.post(URL, headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'}, json=body, timeout=25)
    if r.status_code != 200:
        try:
            msg = r.json().get('error', {}).get('message', '')
        except Exception:
            msg = r.text[:150]
        raise GroqError(r.status_code, msg)
    return r.json()['choices'][0]['message']['content']


def _post_full(messages, key, json_mode=False, max_tokens=None):
    """Returns (text, model). Cleans the key, retries without JSON mode, and moves to the next model if one is retired."""
    key = (key or '').strip().strip('"\'')
    last = None
    for m in models():
        body = dict(model=m, messages=messages, temperature=0)
        if max_tokens:
            body['max_tokens'] = max_tokens
        for use_json in ([True, False] if json_mode else [False]):
            b = dict(body)
            if use_json:
                b['response_format'] = {'type': 'json_object'}
            try:
                return _call(b, key), m
            except GroqError as e:
                last = e
                low = (e.msg or '').lower()
                if e.code == 400 and use_json and ('response_format' in low or 'json' in low):
                    continue            # retry the same model without JSON mode
                if e.code in (400, 404) and 'model' in low:
                    break               # try the next model
                raise
    raise last or GroqError(0, 'no model available')


def _post(messages, key, json_mode=False):
    return _post_full(messages, key, json_mode)[0]


def ping(key):
    """Used by the sidebar button. Returns (ok, message)."""
    try:
        _, m = _post_full([{'role': 'user', 'content': 'Reply with the word OK.'}], key, False, 5)
        return True, 'Connected. Model used: %s.' % m
    except GroqError as e:
        hint = {401: ' The key is not accepted: check it was copied whole, has no extra quotes or spaces, and has not been deleted.',
                429: ' Rate limit reached: wait a minute and try again.'}.get(e.code, '')
        return False, '%s.%s' % (e, hint)
    except Exception as e:
        return False, 'Could not reach Groq (%s).' % type(e).__name__


def clean(f):
    """Keep only values that exist in the rule table's domains, so the AI cannot invent a category."""
    out = dict(project_type=None, land_route=None, exits=[], state=None, entity_type=None, features=[])
    if f.get('project_type') in E.DOMAINS['project_type']: out['project_type'] = f['project_type']
    if f.get('land_route') in E.DOMAINS['land_route']: out['land_route'] = f['land_route']
    out['exits'] = [x for x in (f.get('exits') or []) if x in E.DOMAINS['exit_type']]
    if f.get('state') in STATES: out['state'] = f['state']
    if f.get('entity_type') in ENTITIES: out['entity_type'] = f['entity_type']
    out['features'] = [x for x in (f.get('features') or []) if x in FEATURES]
    return out


def rule_extract(text):
    t = ' ' + text.lower() + ' '
    f = dict(project_type=None, land_route=None, exits=[], state=None, entity_type=None, features=[])
    m = re.search(r'(\d+(?:\.\d+)?)\s*%\s*(?:of\s+)?(?:the\s+)?(?:carpet area\s+)?(?:is\s+|as\s+)?commercial', t) or re.search(r'commercial[^.]{0,40}?(\d+(?:\.\d+)?)\s*%', t)
    resi = 'residential' in t
    if m and resi:
        f['project_type'] = RR if float(m.group(1)) <= 15 else MX
    elif resi and 'commercial' in t:
        f['project_type'] = None
    elif re.search(r'mall|office|commercial|retail|shop|warehouse|it park|business park', t) and not resi:
        f['project_type'] = SA
    if re.search(r'joint development|\bjda\b', t):
        f['land_route'] = 'JDA revenue-share' if 'revenue' in t else 'JDA area-share' if re.search(r'area|share of (the )?(built|space)', t) else None
    elif re.search(r'assign\w* of (the )?(existing )?lease|leasehold assignment|assigned the lease', t):
        f['land_route'] = 'Assignment of leasehold rights'
    elif re.search(r'(30|33|60|90|99)[- ]year', t) and 'lease' in t:
        f['land_route'] = 'Long-term lease (30+ yrs)'
    elif re.search(r'already own|own the land|own land|owned by us|land we own', t):
        f['land_route'] = 'Own land (already held)'
    elif re.search(r'bought|purchase|acquired|outright', t):
        f['land_route'] = 'Outright purchase'
    ex = []
    if re.search(r'before completion|off[- ]plan|pre[- ]sale|under[- ]construction|before (the )?(cc|completion certificate)', t): ex.append('Sell before CC')
    if re.search(r'after completion|ready[- ]to[- ]move|after (the )?(cc|completion certificate)|completed (building|offices)', t): ex.append('Sell after CC')
    if re.search(r'\blet out\b|lease out|rent out|rental|tenants|\bto let\b|leasing', t): ex.append('Lease')
    if re.search(r'plots', t): ex.append('Sell developed plots')
    if re.search(r'own use|captive|own office|our headquarters|own occupation', t): ex.append('Own use (not sold or let)')
    f['exits'] = ex
    for s in STATES:
        if s.lower() in t: f['state'] = s; break
    for e, pat in (('LLP', r'\bllp\b'), ('Partnership', r'partnership'), ('Company', r'pvt|private limited|\bcompany\b|\bltd\b')):
        if re.search(pat, t): f['entity_type'] = e; break
    if 'premium fsi' in t or 'additional fsi' in t: f['features'].append('premium_fsi')
    if re.search(r'\btdr\b|transferable development', t): f['features'].append('tdr_purchase')
    if 'old rate' in t: f['features'].append('old_rate_option')
    if re.search(r'instalment|installment|advance|booking amount', t) and 'Sell after CC' in ex: f['features'].append('advance_before_cc')
    return f


def extract(text, key=None):
    """Returns (fields, source, note)."""
    if key:
        try:
            raw = _post([{'role': 'system', 'content': EXTRACT_PROMPT}, {'role': 'user', 'content': text}], key, True)
            m = re.search(r'\{.*\}', raw, re.S)
            return clean(json.loads(m.group(0))), 'AI (Groq)', 'Read by the AI and limited to categories in the rule table.'
        except Exception as e:  # network, key or JSON problems fall back to the rule-based reader
            why = str(e) if isinstance(e, GroqError) else type(e).__name__
            return clean(rule_extract(text)), 'Keyword reader', 'The AI step failed (%s), so keywords were used.' % why
    return clean(rule_extract(text)), 'Keyword reader', 'No Groq key set, so keywords were used.'


NUM = re.compile(r'\d+(?:\.\d+)?%?')
REF = re.compile(r'(?:Section|Notification|Entry|Circular|Rule|Schedule)\s+[\w/().-]+', re.I)


def allowed_text(l):
    return ' '.join([l.get('treatment') or '', l.get('rate') or '', l.get('public') or '', l.get('itc_note') or '', l.get('note') or ''])


def validate(output, l):
    """Reject wording that adds a number or a legal reference the rule does not contain."""
    src = allowed_text(l)
    nums = set(NUM.findall(src))
    if any(n not in nums for n in NUM.findall(output)):
        return False
    refs = {x.lower() for x in REF.findall(src)}
    return all(x.lower() in refs for x in REF.findall(output))


def explain(l, key=None):
    """Returns (text, source). Falls back to the rule's own text."""
    base = l.get('treatment') or l.get('rate') or ''
    if not key or l['kind'] == 'not_modelled' or not base:
        return base, 'Rule text'
    try:
        out = _post([{'role': 'system', 'content': 'Explain this GST rule for a consultant in at most three plain sentences. Use only the facts in RULE TEXT. Do not add numbers, sections, notifications or rates that are not in RULE TEXT. If it is an open question, say so.'},
                     {'role': 'user', 'content': 'RULE TEXT: ' + allowed_text(l)}], key).strip()
        if validate(out, l):
            return out, 'AI wording, checked against the rule text'
        return base, 'Rule text (the AI wording added something and was rejected)'
    except Exception:
        return base, 'Rule text'
