"""Retrouve le texte chinois de chaque identifiant de traduction à partir de la copie locale du jeu.

Le dépôt public ne contient aucun texte du jeu : les traductions sont indexées par sha1(chinois)[:10].
Ce module reconstruit {id: chinois} depuis les fichiers produits par « maj.py preparer » sur la machine
de l'utilisateur (locres, scan des assets, dialogues à clé), plus les lots locaux s'ils existent.
"""
import os, json, glob, hashlib

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sid(z):
    return hashlib.sha1(z.encode('utf-8')).hexdigest()[:10]


def zh_par_id():
    out = {}
    def add(z):
        if isinstance(z, str) and z: out.setdefault(sid(z), z)
    p = os.path.join(root, 'data', 'unique.json')
    if os.path.exists(p):
        for u in json.load(open(p, encoding='utf-8')): add(u['zh'])
    p = os.path.join(root, 'data', 'scan', 'plausibles.json')
    if os.path.exists(p):
        for x in json.load(open(p, encoding='utf-8')): add(x['text'])
    for n in ('dialogue_cles.json', 'cles_ui.json'):
        p = os.path.join(root, 'data', 'scan', n)
        if os.path.exists(p):
            for z in json.load(open(p, encoding='utf-8')).values(): add(z)
    for f in glob.glob(os.path.join(root, 'lots', '*.json')):          # lots locaux (non versionnés), s'ils existent
        for x in json.load(open(f, encoding='utf-8')): add(x['zh'])
    return out
