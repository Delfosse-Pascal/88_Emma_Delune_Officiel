# -*- coding: utf-8 -*-
"""Mesures des clips vidéo (jamais modifiés) : une seule passe groupée, en cache.

    python _site/videos.py     → cache/videos.json + miniatures/clip-NN.jpg (affiche à 10 %) + miniatures/planche-NN.jpg (10 images)

Pour chaque MP4 : durée, dimensions, affiche à 10 % de la durée (288 × 512), planche de 10 images réparties sur le clip
(10 × 96 × 170, pour le balayage temporel au survol), 3 couleurs dominantes (Pillow quantize sur 64 px), clarté et
chroma moyennes en OKLab, contraste (écart-type de L), courbe de clarté des 10 images.
Cache par taille + date : un clip inchangé n'est jamais relu.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medias  # noqa: E402  (outil(), RACINE, cache JSON)

MINI = os.path.join(medias.SITE, "miniatures")
NB, PW, PH = 10, 96, 170          # images de la planche, taille d'une image


def lister():
    res = []
    for d, sous, fichiers in os.walk(medias.RACINE):
        sous[:] = sorted(s for s in sous if not s.startswith(('.', '_')) and s != 'node_modules')
        res += [os.path.relpath(os.path.join(d, f), medias.RACINE).replace('\\', '/') for f in sorted(fichiers) if f.lower().endswith('.mp4')]
    return res


def sonde(rel):
    out = subprocess.run([medias.FFPROBE, '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height',
                          '-of', 'json', os.path.join(medias.RACINE, rel)], capture_output=True, creationflags=medias.SANS_FENETRE)
    j = json.loads(out.stdout.decode('utf-8', 'replace') or '{}')
    v = [s for s in j.get('streams', []) if s.get('codec_type') == 'video']
    return float(j.get('format', {}).get('duration') or 0), (v[0]['width'], v[0]['height']) if v else (0, 0), any(s.get('codec_type') == 'audio' for s in j.get('streams', []))


def oklab_np(rgb):
    v = rgb / 255.0
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    lms = v @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376], [0.0514459929, 0.1073969566, 0.6299787005]])
    lms = np.cbrt(lms)
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662], [-0.0040720468, 0.4505937099, -0.8086757660]])


def analyse(rel, num):
    duree, (w, h), son = sonde(rel)
    src = os.path.join(medias.RACINE, rel)
    affiche = os.path.join(MINI, f'clip-{num:02d}.jpg')
    subprocess.run([medias.FFMPEG, '-v', 'error', '-y', '-ss', f'{duree * 0.1:.2f}', '-i', src, '-frames:v', '1',
                    '-vf', 'scale=288:512:force_original_aspect_ratio=increase,crop=288:512', '-q:v', '4', affiche],
                   capture_output=True, creationflags=medias.SANS_FENETRE)
    # 10 images réparties (milieu de chaque dixième) : une recherche par image, rapide même sur 30 Mo
    imgs = []
    for k in range(NB):
        out = subprocess.run([medias.FFMPEG, '-v', 'error', '-ss', f'{duree * (k + 0.5) / NB:.2f}', '-i', src, '-frames:v', '1',
                              '-vf', f'scale={PW}:{PH}:force_original_aspect_ratio=increase,crop={PW}:{PH}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             capture_output=True, creationflags=medias.SANS_FENETRE)
        b = out.stdout
        imgs.append(np.frombuffer(b, np.uint8).reshape(PH, PW, 3) if len(b) == PW * PH * 3 else (imgs[-1] if imgs else np.zeros((PH, PW, 3), np.uint8)))
    planche = np.concatenate(imgs, axis=1)
    Image.fromarray(planche).save(os.path.join(MINI, f'planche-{num:02d}.jpg'), quality=72)
    px = np.concatenate([np.asarray(Image.fromarray(i).resize((36, 64))).reshape(-1, 3) for i in imgs]).astype(np.float64)
    lab = oklab_np(px)
    C = np.hypot(lab[:, 1], lab[:, 2])
    q = Image.fromarray(px.reshape(-1, 36, 3).astype(np.uint8)).quantize(6, method=Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[:18]).reshape(6, 3)
    cnt = np.bincount(np.asarray(q).ravel(), minlength=6)
    dom = [pal[i] for i in np.argsort(-cnt) if cnt[i] > 0][:3]
    while len(dom) < 3:
        dom.append(dom[-1])
    courbe = [round(float(oklab_np(i.reshape(-1, 3).astype(np.float64))[:, 0].mean()), 3) for i in imgs]
    return {'duree': round(duree, 3), 'w': w, 'h': h, 'son': son, 'c': ['#%02x%02x%02x' % tuple(int(x) for x in c) for c in dom],
            'L': round(float(lab[:, 0].mean()), 4), 'Lsd': round(float(lab[:, 0].std()), 4), 'C': round(float(C.mean()), 4),
            'Cp': round(float(np.percentile(C, 90)), 4), 'a': round(float(lab[:, 1].mean()), 4), 'b': round(float(lab[:, 2].mean()), 4),
            'courbe': courbe}


def main():
    os.makedirs(MINI, exist_ok=True)
    fichiers = lister()
    cache = medias.lire_json('videos.json', {})
    a_faire = [(k + 1, r) for k, r in enumerate(fichiers) if cache.get(r, {}).get('cle') != medias.cle(r)
               or not os.path.isfile(os.path.join(MINI, f'planche-{k + 1:02d}.jpg'))]
    print(f'Vidéos : {len(fichiers)} clips, {len(a_faire)} à analyser', flush=True)

    def un(x):
        num, r = x
        try:
            m = analyse(r, num)
        except Exception as e:
            return r, None, repr(e)
        m['cle'], m['num'] = medias.cle(r), num
        return r, m, None

    with ThreadPoolExecutor(6) as ex:
        for i, (r, m, err) in enumerate(ex.map(un, a_faire), 1):
            if m:
                cache[r] = m
            else:
                print('  ERREUR', r, err)
            if i % 10 == 0:
                print(f'  {i}/{len(a_faire)}', flush=True)
    medias.ecrire_json('videos.json', {r: cache[r] for r in fichiers if r in cache})
    print('Vidéos : terminé', flush=True)


if __name__ == '__main__':
    main()
