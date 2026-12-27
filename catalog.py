"""Read the community catalog. Only validated IPv4 addresses enter the VPK."""
from ipaddress import IPv4Address

def flatten(groups):
    names, ids, endpoints, seen = set(), set(), set(), set()
    rows = []
    for g in groups:
        name = g['nombre'].strip().casefold()
        gid = g['id_grupo_steam']
        if not name or name in names or type(g['activa']) is not bool or not g['servidores']:
            raise ValueError('Invalid or duplicate community')
        names.add(name)
        if gid is not None:
            if (not isinstance(gid, str) or not gid.isascii() or not gid.isdecimal()
                    or not 0 < int(gid) < 2**32 or gid != str(int(gid))
                    or gid in ids or not g['fuentes']):
                raise ValueError('Invalid, duplicate or undocumented Steam group ID')
            ids.add(gid)
        for row in g['servidores']:
            ip, port = row['ip'], row['puerto']
            addr = IPv4Address(ip)
            if str(addr)!=ip or 0 in addr.packed or not addr.is_global or addr.is_multicast:
                raise ValueError('Expected a public IPv4 without wildcard octets')
            if type(port) is not int or not 1<=port<=65535 or (ip,port) in endpoints:
                raise ValueError('Invalid port or duplicate server')
            endpoints.add((ip,port))
            if g['activa'] and ip not in seen:
                seen.add(ip)
                rows.append(row)
    if not rows:
        raise ValueError('No active filters')
    return rows
