"""Verify the VPK, emulate commands, optionally compare tokenization to the SDK."""
import functools, json, subprocess, sys
import vpk
from catalog import flatten
from build import INFO, SCRIPT, OUT, VERSION, addresses, rules, digest

p=OUT/INFO['archivo']
a=vpk.open(str(p))
assert set(a)=={'addoninfo.txt',SCRIPT}
meta=json.loads((OUT/'sgsf_evidencia.json').read_text(encoding='utf8'))
assert digest(p.read_bytes())==meta['sha256']
assert VERSION.encode() in a['addoninfo.txt'].read() and VERSION==meta['version']
ips=addresses(flatten(INFO['comunidades']))
assert ips==meta['ips']
data=a[SCRIPT].read()
assert data==rules(ips) and data.endswith(b'\n') and b'\r' not in data
lines=data.decode('ascii').splitlines()
assert lines[:len(ips)]==['addip 0 '+ip for ip in ips]
assert all(data.count(('addip 0 '+ip+'\n').encode())==1 for ip in ips)
assert all(len(l)<=240 and ';' not in l and '//' not in l for l in lines)
assert all(l.startswith('alias sgsf_') for l in lines[len(ips):-1])
assert lines[-1]=='sgsf_en'
assert not any(token in data.lower() for token in [b'writeip',b'cc_lang',b'.cfg',b'exec ',b'bind ',b'connect '])
for bad in ['10.0.1.2','10.1.1.5:27015','1.1.1.1;echo','1.2.3.999','x','::1',ips[0]]:
    try:addresses([*flatten(INFO['comunidades']),{'ip':bad}])
    except ValueError:continue
    raise AssertionError(bad)
try:rules(['192.168.1.1']*300)
except ValueError:pass
else:raise AssertionError('Overlong command')

@functools.cache
def parse(s):
    tokens=[c.split() for c in s.split(';')]
    if len(sys.argv)>1:
        raw=subprocess.check_output([sys.argv[1]],input=(s+'\n').encode())
        native=[line.split('\t') for line in raw.decode().splitlines()]
        assert native==tokens, (tokens,native)
    return tokens

aliases={}
log=[]
active={}
def run(s,depth=0):
    assert depth<6
    for cmd,*args in parse(s):
        if cmd=='addip':
            assert args[0]=='0' and len(args)==2 and args[1] in ips
            active[args[1]]=0
        elif cmd=='alias':
            assert args[0].startswith('sgsf_') and len(args[0])<32
            aliases[args[0]]=' '.join(args[1:])
        elif cmd=='echo':log.append(' '.join(args))
        elif cmd=='listip':log.append(list(active))
        else:
            assert not args and cmd in aliases
            run(aliases[cmd],depth+1)
for _ in range(2):
    log.clear()
    for line in lines:run(line)
    assert list(active)==ips and not log
    for cmd in ['sgsf_list','sgsf_lista']:
        run(cmd)
        assert log[-1]==ips
    for lang,word in [('en','shows'),('es','muestra'),('ptbr','mostra')]:
        run('sgsf_'+lang)
        for cmd in ['sgsf_help','sgsf_ayuda','sgsf_ajuda']:
            run(cmd)
            assert word in log[-1]
    run('sgsf_lang')
    assert all('sgsf_'+k in log[-1] for k in ['en','es','ptbr'])
assert list(active)==ips
print('PASS | VPK, IPs, 2 silent loads, 18 help calls, no menu')

# Synthetic examples of shared hosting and community toggles.
def example(name,ip,port,gid=None):
    return dict(nombre=name,id_grupo_steam=gid,fuentes=['test'],activa=True,
                servidores=[dict(ip=ip,puerto=port)])
one=example('One','1.2.3.4',27015,'12')
two=example('Two','1.2.3.4',27016)
assert len(flatten([one,two]))==1
one['activa']=False
assert flatten([one,two])==two['servidores']
one['activa']=True
for bad in [[one,one],[one,example('Alt','1.2.3.5',27019,'12')],
            [one,example('Alt','1.2.3.4',27015)],
            [example('Bad','1.2.3.5',0)],[example('Bad','1.2.3.5',99999)],
            [example('Bad','1.2.0.4',27015)],[example('Bad','1.2.3.5',27015,'12;echo')]]:
    try:flatten(bad)
    except ValueError:continue
    raise AssertionError('accepted invalid community')
print('PASS | catalog, group IDs, toggles, ports and shared addresses')
