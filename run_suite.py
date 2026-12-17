import sys, engine as E, usecases as U
path=sys.argv[1]; rounds=sys.argv[2:] or ['1','2']
rows,cfg=E.load(path)
tot=ok=0; allres=[]
for case in (U.R1 if '1' in rounds else [])+(U.R2 if '2' in rounds else [])+(U.R3 if '3' in rounds else []):
    f,_=U.check(case,rows,cfg); tot+=1; ok+= (not f)
    allres.append((case,f))
    print(('PASS ' if not f else 'FAIL ')+case['id'], case['desc'][:60], '' if not f else '-> '+'; '.join(f)[:230])
print('\nuse cases passed: %d of %d'%(ok,tot))
n,bad=U.invariants(rows,cfg)
print('invariant sweep: %d combinations'%n)
for k,v in bad.items():
    if not k.endswith('#'): print('  ',k,'e.g.',v[0],'(+%d more)'%len(bad.get(k+'#',[])))
if not bad: print('  no violations')
print('table lint:', U.lint(rows,cfg) or 'clean')
print('gating:',U.gating_tests(rows,cfg))
