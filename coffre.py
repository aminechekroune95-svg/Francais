#!/usr/bin/env python3
"""Ouvre sources.bin (fiches, outils, interface) et les audios dans un dossier privé, pour modifier le site.
Usage : BACFR_MDP='…' python3 coffre.py <dossier de destination>      (depuis la racine du dépôt)
Ensuite, depuis ce dossier : python3 outils/build_site.py && python3 outils/publier.py <racine du dépôt>"""
import base64, gzip, hashlib, io, json, os, sys, tarfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
c = json.load(open('coffre.json')); d = base64.b64decode; dst = sys.argv[1]; mdp = os.environ['BACFR_MDP']
cek = AESGCM(hashlib.pbkdf2_hmac('sha256', mdp.encode(), d(c['sel']), c['iter'], 32)).decrypt(d(c['iv']), d(c['cle']), None)
der = lambda i: HKDF(algorithm=hashes.SHA256(), length=32, salt=b'', info=i).derive(cek)
ouvrir = lambda k, b: gzip.decompress(AESGCM(k).decrypt(b[:12], b[12:], None))
os.makedirs(dst, exist_ok=True); tarfile.open(fileobj=io.BytesIO(ouvrir(der(b'sources'), open('sources.bin', 'rb').read()))).extractall(dst, filter='data')
open(f'{dst}/cle.bin', 'wb').write(cek); open(f'{dst}/.mdp', 'w').write(mdp)
json.dump(dict(c, verif=hashlib.sha256(mdp.encode() + cek).hexdigest()), open(f'{dst}/coffre.json', 'w'))
html = open('index.html', encoding='utf-8').read(); i = html.index('const BUILD=') + 12; B = json.loads(html[i:html.index(';\n', i)])
for l in json.loads(ouvrir(der(b'donnees'), open(B['cat'], 'rb').read()))['pistes'].values():
    for p in l:
        n = p['audio'][2:34]; x = Cipher(algorithms.AES(der(b'audio')), modes.CTR(bytes.fromhex(n[:16]) + b'\0' * 8)).decryptor()
        os.makedirs(os.path.dirname(f"{dst}/{p['anc']}"), exist_ok=True); open(f"{dst}/{p['anc']}", 'wb').write(x.update(open(p['audio'], 'rb').read()))
print('ouvert dans', dst)
