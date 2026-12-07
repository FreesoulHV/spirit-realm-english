"""Recense le chinois présent dans les assets extraits (format legacy .uasset/.uexp).

python -I -X utf8 scripts/scan_assets.py <dossier_legacy> <sortie.json>

Pour chaque chaîne UTF-16 contenant un idéogramme, détermine sa forme :
  ftext       : FText « Base » sérialisé (flags, type 0, espace de noms, clé, source)
  bytecode    : EX_TextConst LocalizedText dans le bytecode Blueprint (source, clé, espace de noms)
  fstring     : FString nu (pas de clé : patch binaire nécessaire)
  bytecode_str: EX_UnicodeStringConst nu dans le bytecode
"""
import sys, os, re, json
import numpy as np

HAN = re.compile(r'[一-鿿]')
MAXLEN = 4000


def _ascii_fstr_ending_at(b, end, maxback=520):
    """FString ASCII (ou vide) qui se termine juste avant `end` : renvoie (début, texte) ou None."""
    if end >= 4 and b[end - 4:end] == b'\0\0\0\0':
        return end - 4, ''
    for n in range(1, min(maxback, end - 4) + 1):
        j = end - n - 4
        if int.from_bytes(b[j:j + 4], 'little') == n and b[end - 1] == 0:
            s = b[j + 4:end - 1]
            if all(32 <= c < 127 for c in s):
                return j, s.decode('ascii')
            return None
    return None


def _fstr_ending_at(b, end):
    r = _ascii_fstr_ending_at(b, end)
    if r: return r
    # FString UTF-16 qui se termine avant end
    for n in range(1, 260):
        j = end - 2 * n - 4
        if j < 0: break
        if int.from_bytes(b[j:j + 4], 'little', signed=True) == -n and b[end - 2:end] == b'\0\0':
            try: return j, b[j + 4:end - 2].decode('utf-16-le')
            except UnicodeDecodeError: return None
    return None


def _script_str(b, o):
    """Expression chaîne de bytecode à l'offset o : renvoie (texte, fin) ou None."""
    if o >= len(b): return None
    if b[o] == 0x1F:
        e = b.index(b'\0', o + 1); return b[o + 1:e].decode('latin-1'), e + 1
    if b[o] == 0x34:
        e = o + 1
        while b[e:e + 2] != b'\0\0': e += 2
        return b[o + 1:e].decode('utf-16-le', 'replace'), e + 2
    return None


def scan_bytes(b):
    out = []
    a = np.frombuffer(b, np.uint8)
    if len(a) < 8: return out
    v = (a[:-3].astype(np.uint32) | (a[1:-2].astype(np.uint32) << 8) |
         (a[2:-1].astype(np.uint32) << 16) | (a[3:].astype(np.uint32) << 24)).view(np.int32)
    cand = np.nonzero((v <= -2) & (v >= -MAXLEN))[0]
    seen = set()
    for i in cand.tolist():
        n = -int(v[i]); e = i + 4 + 2 * n
        if e > len(b) or b[e - 2:e] != b'\0\0': continue
        try: s = b[i + 4:e - 2].decode('utf-16-le')
        except UnicodeDecodeError: continue
        if not HAN.search(s) or any(ord(c) < 32 and c not in '\r\n\t' for c in s): continue
        rec = {'off': i, 'text': s, 'form': 'fstring'}
        k = _fstr_ending_at(b, i)
        if k:
            ns = _fstr_ending_at(b, k[0])
            if ns and ns[0] >= 5 and b[ns[0] - 1] == 0:
                rec.update(form='ftext', ns=ns[1], key=k[1], flags=int.from_bytes(b[ns[0] - 5:ns[0] - 1], 'little'))
        out.append(rec); seen.add(i + 4)
    # bytecode : 0x34 + UTF-16 terminé par 0
    # \r et \n (0x0D / 0x0A) font partie des caractères admis : des répliques de dialogue finissent par « \r\n » (08/12)
    # ponctuation générale U+20xx (“ ” … —) et Latin-1 (·) admises aussi : une réplique avec « “ ” » passait à travers (08/12)
    for m in re.finditer(rb'\x34((?:[\x00-\xff][\x4e-\x9f]|[\x20-\x7e]\x00|[\xa0-\xff]\x00|[\x0a\x0d]\x00|[\x00-\xff][\x20\x30\xff]){1,}?)\x00\x00', b):
        st = m.start()
        if st + 1 in seen or (m.end(1) - m.start(1)) % 2: continue
        try: s = m.group(1).decode('utf-16-le')
        except UnicodeDecodeError: continue
        if not HAN.search(s): continue
        rec = {'off': st, 'text': s, 'form': 'bytecode_str'}
        if st >= 2 and b[st - 2] == 0x29 and b[st - 1] == 0x01:
            try:
                k = _script_str(b, m.end()); ns = _script_str(b, k[1]) if k else None
                if k and ns: rec.update(form='bytecode', key=k[0], ns=ns[0])
            except (ValueError, IndexError):
                pass
        out.append(rec)
    return out


SKIP = re.compile(r'/(Textures?|Meshes|Mesh|Materials?|Animations?|Anim|Sounds?|SFX|VFX|Audio|Maps)/|/(T|SM|SK|M|MI|MF|A|AM|ABP|S|NS|P)_', re.I)


def main(root, dst):
    res = []; nfiles = 0
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(('.uexp', '.uasset')): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, root).replace('\\', '/')
            if os.path.getsize(p) > 64 * 1024 * 1024: continue
            b = open(p, 'rb').read(); nfiles += 1
            for r in scan_bytes(b):
                r['file'] = rel; res.append(r)
    json.dump(res, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(nfiles, 'fichiers lus,', len(res), 'chaînes chinoises', dict(Counter(r['form'] for r in res)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
