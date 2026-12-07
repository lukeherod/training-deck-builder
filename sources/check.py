"""Check the source files: YAML parses, every {{facts.key}} resolves, every `prompt-id` reference exists,
the shared content follows the core agenda (../101.md, ../201.md), and no dashes or client names appear in the course layers.
Run from this folder: python check.py   (needs PyYAML: pip install pyyaml)"""
import yaml, re, glob, os
def fm(p):
    t=open(p,encoding='utf-8').read(); return yaml.safe_load(t.split('---')[1]), t
def get(v,s):
    if isinstance(v,dict) and s in v: return v[s]
    if isinstance(v,dict) and isinstance(v.get('value'),dict) and s in v['value']: return v['value'][s]
    raise KeyError(s)
known=set()
for p in glob.glob('*/*.md'):
    known|=set(re.findall(r'^```prompt id=(\S+)',open(p,encoding='utf-8').read(),re.M))
for plat in ['claude','copilot','chatgpt','gemini']:
    facts,ft=fm(plat+'/facts.md'); F=facts['facts']; used=set()
    for lv in ['101','201']:
        p=plat+'/'+lv+'.md'; d,t=fm(p); bad=[]
        for r in re.findall(r'\{\{facts\.([^}]+)\}\}',t):
            parts=r.split('.'); ok=False
            for i in range(len(parts),0,-1):
                k='.'.join(parts[:i])
                if k in F:
                    used.add(k)
                    try:
                        v=F[k]
                        for s in parts[i:]: v=get(v,s)
                        ok=True
                    except Exception: pass
                    break
            if not ok: bad.append(r)
        refs=set(re.findall(r'`([a-z0-9]+(?:-[a-z0-9]+)+)`',t))
        print(p,'unresolved',sorted(set(bad)),'em',t.count('\u2014'),'unknown id refs',sorted(x for x in refs if x not in known))
    for lv in ['101','201']:  # the shared content uses facts too
        for r in re.findall(r'\{\{facts\.([^}]+)\}\}',open('_template/'+lv+'.md',encoding='utf-8').read()):
            parts=r.split('.'); used|={'.'.join(parts[:i]) for i in range(1,len(parts)+1)}&set(F)
    print(plat,'facts',len(F),'checked',sum(1 for v in F.values() if v.get('checked')),'unused',[k for k in F if k not in used],'em',ft.count('\u2014'))

# Shared templates: which fact keys each platform still lacks before the template can build for it.
for lv in ['101','201']:
    p='_template/'+lv+'.md'
    if not os.path.exists(p): continue
    d,t=fm(p)
    keys=sorted(set(re.findall(r'\{\{facts\.([^}]+)\}\}',t)))
    print(p,'em',t.count('\u2014'),'keys',len(keys))
    for plat in ['claude','copilot','chatgpt','gemini']:
        F=fm(plat+'/facts.md')[0]['facts']
        print('  ',plat,'missing',[k for k in keys if not any('.'.join(k.split('.')[:i]) in F for i in range(len(k.split('.')),0,-1))])

# Layers: the shared content follows the core agenda, platform layers override only real sections,
# required_facts matches the keys used, and no client name appears in the core, shared or platform files.
# Names guarded: the private client register (AIRE_CLIENT_REGISTER or ../reference/client-register.txt)
# and each example client's full name.
import os
clients=set()
reg=os.environ.get('AIRE_CLIENT_REGISTER','../reference/client-register.txt')
if os.path.exists(reg):
    for line in open(reg,encoding='utf-8'):
        line=line.strip()
        if line and not line.startswith('#'):
            clients.add(line[5:].strip().lower() if line.startswith('case:') else line.lower())
for p in glob.glob('../examples/*/client.md'):
    name=str(fm(p)[0].get('client','')).split('(')[0].strip()
    if name: clients.add(name.lower())
for lv in ['101','201']:
    core=fm('../'+lv+'.md')[0]['sections']; ids={s['id'] for s in core}
    d,t=fm('_template/'+lv+'.md')
    heads=[h.lower().replace(' (written from outline)','') for h in re.findall(r'^## (.+)$',t,re.M)]
    used={'.'.join(k.split('.')[:2]) for k in re.findall(r'\{\{facts\.([^}]+)\}\}',t)}
    print('_template/'+lv+'.md',
          'sections missing',[s['id'] for s in core if not any(s['title'].lower() in h for h in heads)],
          'required_facts off',sorted(used^set(d.get('required_facts',[]))))
    files=['../'+lv+'.md','_template/'+lv+'.md']+[p+'/'+lv+'.md' for p in ['claude','copilot','chatgpt','gemini']]
    for p in files[2:]:
        bad=[k for k in (fm(p)[0].get('section_overrides') or {}) if k not in ids]
        if bad: print('  ',p,'overrides unknown sections',bad)
    for p in files+([q+'/facts.md' for q in ['claude','copilot','chatgpt','gemini']] if lv=='101' else []):
        t=open(p,encoding='utf-8').read()
        hits=sorted({w for w in clients if re.search(r'(?<![\w@-])'+re.escape(w)+r'(?![\w@-])',t,re.I)})
        if hits or '\u2013' in t or '\u2014' in t: print('  ',p,'client names',hits,'dashes',t.count('\u2013')+t.count('\u2014'))
print('clients guarded:',len(clients))
