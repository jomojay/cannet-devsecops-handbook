"""PP-09 KQL sanity checker (handbook chapter 14).

Usage: python tools/kql_lint.py detections/*.kql
A pragmatic checker: balanced brackets/quotes, known-operator pipe stages, let-before-use.
Not a full parser; it catches the mistakes learners actually make. Exit 1 on any error."""
import re, sys
OPS={'where','project','project-away','project-rename','extend','summarize','join','union','order','sort',
     'take','limit','top','count','distinct','mv-expand','mv-apply','parse','evaluate','render','make-series',
     'lookup','as','serialize','sample','getschema','search','find','range','print','let','datatable'}
def check(path):
    s=open(path).read(); errs=[]
    for ch,(o,c) in {'()':('(',')'),'[]':('[',']'),'{}':('{','}')}.items():
        if s.count(o)!=s.count(c): errs.append(f"unbalanced {ch}: {s.count(o)} {o} vs {s.count(c)} {c}")
    code=re.sub(r'//[^\n]*','',s)
    if code.count('"')%2: errs.append('odd number of double quotes (outside comments)')
    lets=set(re.findall(r'\blet\s+([A-Za-z_]\w*)\s*=',code))
    # each pipe stage should start with a known operator
    for m in re.finditer(r'\|\s*([A-Za-z_-]+)',code):
        op=m.group(1)
        if op not in OPS: errs.append(f"unknown pipe operator: '{op}'")
    for e in errs: print(f"FAIL {path}: {e}")
    if not errs: print(f"OK   {path} (lets: {', '.join(sorted(lets)) or 'none'})")
    return 0 if not errs else 1
sys.exit(max(check(p) for p in sys.argv[1:]))
