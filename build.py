"""Build the standalone SGSF VPK with its startup script."""
import hashlib, ipaddress, json, tempfile
from pathlib import Path
import vpk
from catalog import flatten

VERSION = '1.0.0'
ROOT = Path(__file__).resolve().parent
OUT = ROOT/'dist'
SCRIPT = 'testscripts/sgsf_rules.txt'
INFO = json.loads((ROOT/'servers.json').read_text(encoding='utf8'))

def digest(data):
    return hashlib.sha256(data).hexdigest()

def addresses(rows):
    ips = []
    for entry in rows:
        ip = ipaddress.IPv4Address(entry['ip'])
        if str(ip) != entry['ip'] or 0 in ip.packed or str(ip) in ips:
            raise ValueError('Duplicate, invalid or wildcard IPv4')
        ips.append(str(ip))
    if not ips:
        raise ValueError('IP list is empty')
    return ips

def rules(ips):
    # Each language assigns the help alias in memory, on request.
    actions = ['addip 0 '+ip for ip in ips]
    actions += [
        'alias sgsf_list listip', 'alias sgsf_lista listip',
        'alias sgsf_ayuda sgsf_help','alias sgsf_ajuda sgsf_help',
        'alias sgsf_lang echo [SGSF] sgsf_en / sgsf_es / sgsf_ptbr',
    ]
    for code,help_text in [
        ('en','sgsf_list shows filters | addip 0 IP to filter | removeip IP to remove'),
        ('es','sgsf_lista muestra filtros | addip 0 IP filtra | removeip IP retira'),
        ('ptbr','sgsf_lista mostra filtros | addip 0 IP filtra | removeip IP remove'),
    ]:
        actions.append('alias sgsf_'+code+' alias sgsf_help echo [SGSF] '+help_text+' | sgsf_lang')
    actions.append('sgsf_en')
    # Keep individual lines short. The reader treats semicolons as separators.
    if any(len(a)>240 or ';' in a or '\n' in a or '//' in a for a in actions):
        raise ValueError('Malformed or overlong line')
    data=('\n'.join(actions)+'\n').encode('ascii')
    if len(data)>4096:
        raise ValueError('Too many commands for the tested startup budget')
    return data

def build():
    ips=addresses(flatten(INFO['comunidades']))
    script=rules(ips)
    metadata=f'''"AddonInfo"
{{
    "addonTitle" "Steam Group Server Filter"
    "addonSteamAppID" "550"
    "addonVersion" "{VERSION}"
    "addonContent_Script" "1"
    "addonDescription" "Add Test_StartScript sgsf_rules.txt to your client autoexec.cfg once and restart L4D2. {len(ips)} IPs, all ports. Console help via sgsf_help. Remove the line before uninstalling."
}}
'''.replace('\n','\r\n').encode('ascii')
    files={'addoninfo.txt':metadata,SCRIPT:script}
    OUT.mkdir(exist_ok=True,parents=True)
    dest=OUT/'steam_group_server_filter.vpk'
    with tempfile.TemporaryDirectory() as tmp:
        for name,content in files.items():
            p=Path(tmp)/name
            p.parent.mkdir(exist_ok=True,parents=True)
            p.write_bytes(content)
        pack=vpk.new(tmp)
        pack.version=1
        pack.save(str(dest))
    actual=vpk.open(str(dest))
    if set(actual)!=set(files) or not all(actual[k].read()==v for k,v in files.items()):
        raise ValueError('VPK verification failed')
    evidence=dict(INFO,version=VERSION,sha256=digest(dest.read_bytes()),
                  contenido=sorted(files),ips=ips,bytes_script=len(script))
    (OUT/'sgsf_evidencia.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(VERSION,ips,len(script),dest.stat().st_size,evidence['sha256'])
if __name__=='__main__':
    build()
