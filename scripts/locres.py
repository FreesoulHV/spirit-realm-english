"""Lecture / écriture des fichiers Unreal .locres (versions 0 à 3) et lecture .locmeta.

read_locres conserve les hachages d'origine (espaces de noms, clés, texte source) :
write_locres les réécrit tels quels, on ne change que les textes localisés.
"""
import struct

LOCRES_MAGIC = bytes.fromhex('0E147475674A03FC4A15909DC3377F1B')


class _R:
    def __init__(self, b): self.b, self.o = b, 0
    def u8(self): v = self.b[self.o]; self.o += 1; return v
    def u32(self): v = struct.unpack_from('<I', self.b, self.o)[0]; self.o += 4; return v
    def i32(self): v = struct.unpack_from('<i', self.b, self.o)[0]; self.o += 4; return v
    def i64(self): v = struct.unpack_from('<q', self.b, self.o)[0]; self.o += 8; return v
    def fstr(self):
        n = self.i32()
        if n == 0: return ''
        if n < 0:
            n = -n; s = self.b[self.o:self.o + 2 * n].decode('utf-16-le'); self.o += 2 * n
        else:
            s = self.b[self.o:self.o + n].decode('latin-1'); self.o += n
        return s.rstrip('\x00')


class Locres:
    """namespaces : liste de (hash_ns, nom_ns, [(hash_cle, cle, hash_source, texte), ...])"""
    def __init__(self, version, namespaces):
        self.version, self.namespaces = version, namespaces

    def items(self):
        for _, ns, keys in self.namespaces:
            for _, k, _, t in keys:
                yield (ns, k), t

    def as_dict(self):
        return dict(self.items())

    def map_texts(self, fn):
        """fn((ns, cle), texte) -> nouveau texte"""
        self.namespaces = [(h, ns, [(kh, k, sh, fn((ns, k), t)) for kh, k, sh, t in keys])
                           for h, ns, keys in self.namespaces]


def read_locres(path):
    r = _R(open(path, 'rb').read())
    if r.b[:16] != LOCRES_MAGIC:
        raise ValueError('locres v0 non géré')
    r.o = 16; ver = r.u8()
    if ver < 2:
        raise ValueError(f'locres v{ver} non géré')
    off = r.i64(); save = r.o; r.o = off
    strings = []
    for _ in range(r.i32()):
        s = r.fstr(); r.i32(); strings.append(s)
    r.o = save
    r.u32()
    nss = []
    for _ in range(r.u32()):
        h = r.u32(); ns = r.fstr(); keys = []
        for _ in range(r.u32()):
            kh = r.u32(); k = r.fstr(); sh = r.u32(); keys.append((kh, k, sh, strings[r.i32()]))
        nss.append((h, ns, keys))
    return Locres(ver, nss)


def _fstr(s):
    if s == '':
        return struct.pack('<i', 0)
    try:
        b = (s + '\x00').encode('ascii'); return struct.pack('<i', len(b)) + b
    except UnicodeEncodeError:
        b = (s + '\x00').encode('utf-16-le'); return struct.pack('<i', -(len(b) // 2)) + b


def write_locres(loc, path):
    strings, index, refs = [], {}, []
    body = bytearray()
    total = sum(len(keys) for _, _, keys in loc.namespaces)
    body += struct.pack('<I', total) + struct.pack('<I', len(loc.namespaces))
    for h, ns, keys in loc.namespaces:
        body += struct.pack('<I', h) + _fstr(ns) + struct.pack('<I', len(keys))
        for kh, k, sh, t in keys:
            if t not in index:
                index[t] = len(strings); strings.append(t); refs.append(0)
            refs[index[t]] += 1
            body += struct.pack('<I', kh) + _fstr(k) + struct.pack('<Ii', sh, index[t])
    head = LOCRES_MAGIC + bytes([loc.version])
    off = len(head) + 8 + len(body)
    tail = bytearray(struct.pack('<i', len(strings)))
    for s, n in zip(strings, refs):
        tail += _fstr(s) + struct.pack('<i', n)
    with open(path, 'wb') as f:
        f.write(head + struct.pack('<q', off) + body + tail)


def read_locmeta(path):
    r = _R(open(path, 'rb').read())
    r.o = 16; ver = r.u8()
    meta = {'version': ver, 'native_culture': r.fstr(), 'native_locres': r.fstr()}
    if ver >= 1: meta['compiled_cultures'] = [r.fstr() for _ in range(r.i32())]
    return meta
