"""Remplace des FString dans un package legacy (.uasset + .uexp) et recale les tailles.

Ce qui bouge quand une chaîne change de longueur :
  - SerialSize de l'export qui la contient, SerialOffset des exports suivants (table des exports, .uasset)
  - BulkDataStartOffset (= taille totale - 4) dans le résumé du package
Le contenu des exports n'a pas d'offset interne pour une table de données (propriétés non versionnées) ;
ne PAS utiliser sur du bytecode Blueprint (sauts codés en offsets).
"""
import struct


def fstring_bytes(s):
    if s == '':
        return struct.pack('<i', 0)
    try:
        b = (s + '\0').encode('ascii'); return struct.pack('<i', len(b)) + b
    except UnicodeEncodeError:
        b = (s + '\0').encode('utf-16-le'); return struct.pack('<i', -(len(b) // 2)) + b


def read_fstring(b, o):
    n = struct.unpack_from('<i', b, o)[0]
    if n == 0: return '', 4
    if n < 0: return b[o + 4:o + 4 - 2 * n - 2].decode('utf-16-le'), 4 - 2 * n
    return b[o + 4:o + 4 + n - 1].decode('latin-1'), 4 + n


def find_exports(ua, H, E):
    """Couples (pos_size, pos_offset) de la table des exports : offsets chaînés de H à H+E-4."""
    end = H + E - 4
    cands = {}
    for i in range(0, len(ua) - 16):
        size, off = struct.unpack_from('<qq', ua, i)
        if H <= off < end and 0 < size <= end - off:
            cands.setdefault(off, []).append((i, size))
    chain, off = [], H
    while off < end:
        opts = cands.get(off)
        if not opts: raise ValueError(f'chaîne des exports rompue à {off}')
        if len(opts) > 1:
            # la table des exports est contiguë : préférer l'entrée à pas constant de la précédente
            opts = sorted(opts, key=lambda t: abs(t[0] - (chain[-1][0] if chain else t[0])))
        i, size = opts[0]; chain.append((i, off, size)); off += size
    return chain


def inplace_bytecode(ue, edits):
    """Chaînes de bytecode remplacées À TAILLE ÉGALE (les sauts du bytecode sont des offsets).
    EX_UnicodeStringConst (0x34, UTF-16, n car. + nul = 2n+3 octets) devient EX_StringConst
    (0x1F, ASCII complété d'espaces jusqu'à 2n+1 car. + nul) : même longueur.
    edits : {offset_de_l_opcode: (texte_attendu, nouveau_texte_ascii)}"""
    ue = bytearray(ue)
    for o, (old, new) in edits.items():
        n = len(old); end = o + 1 + 2 * n
        if ue[o] != 0x34 or ue[o + 1:end].decode('utf-16-le') != old or ue[end:end + 2] != b'\0\0':
            raise ValueError(f'bytecode inattendu à {o} pour {old!r}')
        b = new.encode('ascii')
        if len(b) > 2 * n + 1: raise ValueError(f'trop long pour le bytecode : {new!r}')
        ue[o:end + 2] = b'\x1f' + b.ljust(2 * n + 1, b' ') + b'\0'
    return bytes(ue)


def patch_package(ua_path, ue_path, edits, out_ua, out_ue, inplace=None):
    """edits : {offset_dans_uexp_du_prefixe: (texte_attendu, nouveau_texte)}"""
    ua = bytearray(open(ua_path, 'rb').read()); ue = open(ue_path, 'rb').read()
    if inplace: ue = inplace_bytecode(ue, inplace)
    H, E = len(ua), len(ue)
    if ue[-4:] != b'\xc1\x83\x2a\x9e': raise ValueError('fin de .uexp inattendue')
    chain = find_exports(ua, H, E)
    bulk = [i for i in range(0, len(ua) - 8) if struct.unpack_from('<q', ua, i)[0] == H + E - 4]
    bulk = [i for i in bulk if i not in {c[0] + 8 for c in chain}]
    # le résumé du package est en tête de fichier : en cas de doublon, garder l'occurrence du résumé
    if len(bulk) > 1 and min(bulk) < 1024: bulk = [min(bulk)]
    if len(bulk) != 1: raise ValueError(f'BulkDataStartOffset ambigu : {bulk}')
    out = bytearray(); pos = 0; deltas = []  # (offset_absolu_dans_le_package, delta)
    for o in sorted(edits):
        old, new = edits[o]
        cur, ln = read_fstring(ue, o)
        if cur != old: raise ValueError(f'à {o} : {cur!r} au lieu de {old!r}')
        out += ue[pos:o]; nb = fstring_bytes(new); out += nb; pos = o + ln
        deltas.append((H + o, len(nb) - ln))
    out += ue[pos:]
    total = sum(d for _, d in deltas)
    for i, off, size in chain:
        grow = sum(d for p, d in deltas if off <= p < off + size)
        before = sum(d for p, d in deltas if p < off)
        struct.pack_into('<qq', ua, i, size + grow, off + before)
    struct.pack_into('<q', ua, bulk[0], H + E - 4 + total)
    open(out_ua, 'wb').write(ua); open(out_ue, 'wb').write(out)
    return total
