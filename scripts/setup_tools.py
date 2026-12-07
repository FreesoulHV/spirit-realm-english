"""Installs the external tools into tools/ (not versioned). Run once after cloning.

python -X utf8 scripts/setup_tools.py [--steamcmd]

  retoc v0.1.5     IoStore (.utoc/.ucas) <-> legacy assets        https://github.com/trumank/retoc
  repak v0.2.3     legacy .pak                                   https://github.com/trumank/repak
  UE4SS v4.0.0     Lua scripting (NPC names add-on)              https://github.com/UE4SS-RE/RE-UE4SS
  pypinyin, pillow Python libraries, into tools/pylib
  SteamCMD         only with --steamcmd (Workshop upload)        https://developer.valvesoftware.com/wiki/SteamCMD
Each download is checked against the publisher's .sha256 file when one exists.
"""
import os, sys, io, zipfile, hashlib, subprocess, urllib.request

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tools = os.path.join(root, 'tools')
UA = {'User-Agent': 'spirit-realm-en-setup'}

TOOLS = [
    ('retoc', 'https://github.com/trumank/retoc/releases/download/v0.1.5/retoc_cli-x86_64-pc-windows-msvc.zip', True),
    ('repak', 'https://github.com/trumank/repak/releases/download/v0.2.3/repak_cli-x86_64-pc-windows-msvc.zip', True),
    ('UE4SS_v4.0.0/x', 'https://github.com/UE4SS-RE/RE-UE4SS/releases/download/v4.0.0/UE4SS_v4.0.0.zip', False),
]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r:
        return r.read()


def install(dest, url, has_sha):
    out = os.path.join(tools, dest)
    if os.path.isdir(out) and os.listdir(out):
        print(f'{dest}: already present'); return
    data = get(url)
    if has_sha:
        expected = get(url + '.sha256').decode().split()[0].lower()
        if hashlib.sha256(data).hexdigest() != expected: sys.exit(f'{dest}: sha256 mismatch, aborting')
    os.makedirs(out, exist_ok=True)
    zipfile.ZipFile(io.BytesIO(data)).extractall(out)
    # some archives put the exe in a subfolder: bring it up next to the folder name the scripts expect
    for dp, _, fs in os.walk(out):
        for f in fs:
            if f in ('retoc.exe', 'repak.exe') and dp != out: os.replace(os.path.join(dp, f), os.path.join(out, f))
    print(f'{dest}: installed from {url}')


for d, u, s in TOOLS: install(d, u, s)
subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--target', os.path.join(tools, 'pylib'), 'pypinyin', 'pillow'], check=True)
print('pylib: pypinyin, pillow')
if '--steamcmd' in sys.argv:
    install('steamcmd', 'https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip', False)
