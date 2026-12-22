# -*- coding: utf-8 -*-
"""Sélénophone — générateur du site des 88 clips d'Emma Delune (+ 106 chansons et musiques). Prompt v8.

Relance (depuis n'importe où) :  python _site\\generer.py            (tout, inscription comprise)
                                  python _site\\generer.py --sans-inscription
Lit   : Emma_Delune_Officiel/**.mp4|mp3, Mp3_Delune/*.mp3, musique/*.mp3 — jamais modifiés — via les caches de
        videos.py (couleurs, affiches, planches de 10 images) et medias.py (sondes, analyses, spectres).
Écrit : index.html, pages/*.html (88 fiches + carte + écoute + suite), _site/ambiances.js, _site/donnees.js,
        _site/spectres/p*.js, _site/musique.html, puis contrôle le contraste (échec = code de sortie 1) et inscrit le site.
"""
import base64
import bisect
import colorsys
import datetime
import html
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SITE)
BUREAU = os.path.normpath(os.path.join(RACINE, ".."))
BIBLIO = os.path.join(BUREAU, "11111111", "_Bibliotheque_Sites")
PAGES = os.path.join(RACINE, "pages")
ID = os.path.basename(RACINE)
AUJOURDHUI = datetime.date.today().isoformat()
NB_GRAINES = 16
PALETTE = "elegance"   # prompt §6.0 : réponse « Au choix » du 21-12-2026 → Élégance (clips N&B et lumière de scène chaude, tenues noires)
# Les 10 palettes du prompt (§6.0) : slug, nom, couleurs dominantes (départ, ajustées par ajuster()), fond nuit.
PALETTES = [
    ("inferno", "Inferno", ["#e3261c", "#ff7a1a", "#ffd23f"], "#1a0604"),
    ("volcan", "Volcan", ["#c8141e", "#ff6a13", "#0e0a09"], "#0e0a09"),
    ("neon", "Néon futuriste", ["#8b2cf5", "#ff1fc4", "#ff7ad1"], "#12061f"),
    ("ocean", "Océan", ["#19d3c5", "#00b4f0", "#0b3a7a"], "#03121c"),
    ("nature", "Nature", ["#12b886", "#1f5c3a", "#d9a930"], "#07130c"),
    ("royal", "Royal", ["#4a1782", "#d4af37", "#0b0710"], "#0b0710"),
    ("glacial", "Glacial", ["#f4f9ff", "#b9c3cf", "#7cc6ee"], "#0a141c"),
    ("sunset", "Sunset", ["#ff7b1c", "#ff5e62", "#ff8fb8", "#7a3fa3"], "#1a0a14"),
    ("elegance", "Élégance", ["#c8783a", "#2f3137", "#0c0c0e"], "#0c0c0e"),
    ("galaxie", "Galaxie", ["#2e1d7a", "#7c3aed", "#ff5fd2"], "#07051a"),
]
NUIT, CREME, CUIVRE = "#0c0c0e", "#f3efe8", "#e0965a"   # couleurs fixes de l'univers : nuit lunaire, régolithe éclairé, cuivre

sys.path.insert(0, SITE)
import medias  # noqa: E402  (mesures audio et cache)

MODULES = {
    "galaxie": True, "curseur": True, "dock": True, "roue": True, "inondation": True, "lumiere": True, "aurore": True,
    "revelations": True, "camera": True, "decodage": True, "barre": True, "console": True, "allumage": True, "veille": True,
    "mur": True, "carte": True, "spectacle": True, "spectre": True, "onde": True, "ruban": True, "du_jour": True,
    "narration": False, "png": False, "garde_fou": True,
    "calendrier": True, "eclipse": True, "sillage": True, "suite": True,
    "forge": False, "croquis": False, "sextuors": False, "carotte": False, "eclate": False, "rosace": False, "verrier": False,
    "eventail": False, "maillage": False, "atelier": False, "laboratoire": False, "synesthesie": False, "pupitre": False,
    "capteurs": False, "ia_locale": False, "sons": False, "hud": False, "verre": False, "inclinaison": False,
}

# Familles de lumière, calculées sur les 10 images de chaque clip (videos.py) : chroma, clarté et axe b d'OKLab.
FAMILLES = [("noir-et-blanc", "Noir et blanc"), ("clair-obscur", "Clair-obscur"), ("lumiere-chaude", "Lumière chaude"),
            ("lumiere-froide", "Lumière froide"), ("teintes-douces", "Teintes douces")]
TOUTES_FAMILLES = FAMILLES
# Les 88 clips, dans l'ordre des dossiers, font une lunaison de 8 phases × 11 lunes.
PHASES = [("nouvelle-lune", "Nouvelle lune"), ("premier-croissant", "Premier croissant"), ("premier-quartier", "Premier quartier"),
          ("gibbeuse-croissante", "Gibbeuse croissante"), ("pleine-lune", "Pleine lune"), ("gibbeuse-decroissante", "Gibbeuse décroissante"),
          ("dernier-quartier", "Dernier quartier"), ("dernier-croissant", "Dernier croissant")]
STRATES = PHASES
# Relevé à l'œil sur l'affiche de chaque clip (image à 10 %) : les paroles incrustées à cet instant (vide s'il n'y en a pas) et la scène.
LECTURES = """
01|C'est pas|en studio, veste rose et casque
02|encore plus bas|au micro dans une lumière rouge
03|détruit.|dans la pénombre rouge
04|c'est pas un défaut,|dans la pénombre rouge
05||en robe blanche sur un fond bleu
06|même quand tout|en studio, casque et larmes
07|elle aime ou elle|en studio, casque sur les oreilles
08|et toi t'as même|en studio, casque sur les oreilles
09|je le sais,|en studio, casque sur les oreilles
10|même quand tout|de profil au micro, en noir et blanc
11|tout trop fort.|de profil au micro, en noir et blanc
12|elle aime ou elle|en voiture, lunettes noires
13|VERSEAU.|en studio, casque sur les oreilles
14|Elle est scorpion|une foule sous les paillettes roses
15|la regarde.|couronnée d'or
16|qui a fait déborder|au micro, en larmes, en noir et blanc
17|nous éloigne|peinte sur un tabouret, dans l'ocre
18|sent de trop.|de profil au micro, en noir et blanc
19|Fina|sur une chaise, devant des silhouettes
20||deux mains serrées
21|nous éloigne|de profil au micro, en noir et blanc
22|je suis le fantôme|de profil, dans la nuit bleue
23|qui a fait déborder|en studio, casque et larmes
24|je dors avec ton|de profil dans la brume bleue
25||le visage fêlé d'or, en noir et blanc
26|Alors j'ai souri|le visage fêlé d'or
27|j'ai tout donné.|dans un studio boisé
28|qui a fait déborder|au bord des falaises
29|nous éloigne|dans la brume des falaises
30|à l'absence.|en robe blanche sur les falaises
31|nous éloigne|devant la mer au crépuscule
32|nous éloigne|dans un champ de coquelicots
33|nous éloigne|épaules nues dans la lumière rouge
34|à porter|dans la lumière rouge
35|qui a fait déborder|dans la brume des falaises
36|nous éloigne|au-dessus d'un village de la côte
37|nous éloigne|en robe noire sur scène, près du piano
38||au sommet d'un fjord
39||contre un mur ocre, en plein soleil
40|nous éloigne|dans un champ de lupins
41|j'ai confondu|de profil au micro, en noir et blanc
42|RIEN POUR ELLE|dans le désert
43|quelqu'un de|dans la lumière rouge
44|qui a fait déborder|devant les montagnes
45|même quand tout|en concert en plein air
46|nous éloigne|au micro de studio, lumière chaude
47||de profil dans la lumière dorée
48||dans la brume des falaises
49|dress on tonight,|à la guitare
50||sur scène, entre rouge et bleu
51|à toi.|sous un faisceau, sur une grande scène
52|semaines.|sur scène, dans le bleu
53|je le sais,|sur scène avec un guitariste
54|demain.|au micro, entre rouge et bleu
55|nous éloigne|sur les toits de Paris
56|pas par hasard.|près d'une lampe, la ville en bleu
57|quelqu'un de|en chemise blanche, en noir et blanc
58||une robe rouge dans un salon
59|nous éloigne|en chemise blanche, en noir et blanc
60||en trench sous la pluie
61|nous éloigne|dans un escalier, en noir et blanc
62||tirée par la main dans la rue
63||en tailleur rouille, au micro ancien
64||dans une laverie, en robe pailletée
65|nous éloigne|devant un fond jaune, en plein champ
66||dans une rue pavée, la nuit
67|tu m'aimes mal,|dans une bibliothèque, en noir et blanc
68|Même quand tout nous éloigne|en tailleur rouille, au micro ancien
69|et j'le sais,|en studio, en noir et blanc
70|je suis devenu|sur la tour Eiffel au couchant
71|quelqu'un de|en pull blanc, en noir et blanc
72||dessinée, à la fenêtre, un téléphone
73|quand je pense|allongée, casque blanc
74|someone good|en voiture la nuit, en noir et blanc
75|that you found|devant un train qui passe
76|Ce son a été écrit pour toi|face au micro ancien
77|cross my mind. Even|de profil au micro, en noir et blanc
78|that you found|au micro ancien, en noir et blanc
79|On riait pour|en pull blanc
80||un verre dans une cuisine
81|Even when everything's|au micro ancien, en noir et blanc
82|Even when everything's|au micro de studio, lumière chaude
83||en chemise blanche, sur une banquette
84|Fin|sur une chaise, devant des silhouettes
85||en veste noire, la bouche ouverte
86|Tonight,|au micro, en larmes
87||au micro ancien, dans les lumières
88|that you found|au micro ancien, en noir et blanc
"""

NOMS_COULEURS = [
    ("bleu nuit", "#191970"), ("bleu marine", "#1b2a5c"), ("bleu roi", "#2b4fd8"), ("bleu outremer", "#3f51b5"),
    ("bleu azur", "#2f9bff"), ("bleu ciel", "#87ceeb"), ("bleu pervenche", "#a8b4f0"), ("bleu glacier", "#cfe3f5"),
    ("bleu pétrole", "#155a72"), ("bleu acier", "#4682b4"), ("bleu ardoise", "#3e5068"), ("bleu cobalt", "#004e92"),
    ("turquoise", "#30d5c8"), ("cyan", "#00c8e0"), ("aigue-marine", "#7fe0d0"), ("vert d’eau", "#9fe2c8"), ("bleu sarcelle", "#0f7c80"),
    ("vert émeraude", "#16a37a"), ("vert menthe", "#4ccb9a"), ("vert jade", "#2f9e83"), ("vert sapin", "#0d4a3c"), ("vert forêt", "#245c3a"),
    ("vert sauge", "#86b08a"), ("vert pomme", "#6cc644"), ("vert anis", "#b8e65a"), ("vert tilleul", "#d4f07a"), ("vert olive", "#6b7a2a"),
    ("jaune citron", "#f5e52a"), ("jaune soleil", "#ffd200"), ("jaune paille", "#ede08a"), ("jaune moutarde", "#d9a521"),
    ("or", "#e6b422"), ("miel", "#e8a33d"), ("orange", "#f7931e"), ("mandarine", "#ff8a3d"), ("abricot", "#fbb48a"),
    ("pêche", "#ffd2b0"), ("saumon", "#fa8f78"), ("corail", "#ff6f61"), ("vermillon", "#e8371c"), ("rouge vif", "#e81e2c"),
    ("rouge framboise", "#d6254d"), ("carmin", "#b01030"), ("bordeaux", "#6a1530"), ("lie-de-vin", "#7a2e4d"),
    ("prune", "#5e2750"), ("aubergine", "#3b1c3a"), ("rose bonbon", "#f45db0"), ("rose fuchsia", "#ff0090"),
    ("rose framboise", "#e0457b"), ("rose poudré", "#f2c4ce"), ("vieux rose", "#c48a8f"), ("magenta", "#e100c8"),
    ("orchidée", "#c060c0"), ("mauve", "#b48ccf"), ("lavande", "#c6b8f2"), ("lilas", "#dcc6f5"), ("violet", "#7f00ff"),
    ("améthyste", "#9b59d0"), ("pourpre", "#6a2c91"), ("indigo", "#3a0ca3"), ("violet nuit", "#2a1f5c"),
    ("blanc", "#f7f7f7"), ("gris perle", "#dcdde2"), ("gris tourterelle", "#a59f97"), ("gris", "#808080"), ("gris ardoise", "#4a4e57"),
    ("anthracite", "#333333"), ("noir", "#0c0c0c"),
    ("sable", "#d4a574"), ("caramel", "#c2864f"), ("havane", "#a67c52"), ("chocolat", "#5a3420"), ("braise", "#c8431f"),
    ("ambre", "#e0901a"), ("cuivre", "#b86b3a"), ("bronze", "#9a7a3a"), ("céladon", "#9ec9a8"), ("glycine", "#9f8fd8"),
]


# ------------------------------------------------------------------------------------------------ couleurs
def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexa(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)


def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def lum(c):
    r, g, b = (lin(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def oklab(c):
    r, g, b = (lin(x) for x in c)
    l_ = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_ = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_ = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (x ** (1 / 3) for x in (l_, m_, s_))
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def chroma(c):
    _, a, b = oklab(c)
    return math.hypot(a, b)


def oklch_rgb(L, C, h):
    """OKLCH → sRGB 0–255, chroma réduite jusqu'à entrer dans la gamme."""
    for _ in range(40):
        a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
               -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
               -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
        if all(-1e-4 <= v <= 1.0001 for v in rgb):
            return tuple(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) for v in (max(0, min(1, x)) for x in rgb))
        C *= 0.9
    return (L * 255,) * 3


def dist(a, b):
    return math.dist(oklab(a), oklab(b))


def hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return hx(hexa((r * 255, g * 255, b * 255)))


def vers_hls(c):
    return colorsys.rgb_to_hls(*(x / 255 for x in c))


assert abs(ratio((255, 255, 255), (0, 0, 0)) - 21) < 1e-6 and hexa(hx("#13547a")) == "#13547a"
assert dist(oklch_rgb(0.7, 0.1, 140), oklch_rgb(0.7, 0.1, 140)) == 0 and hexa(oklch_rgb(1, 0, 0)) == "#ffffff"
NC_LAB = [(n, oklab(hx(h))) for n, h in NOMS_COULEURS]


def nom_couleur(c):
    o = oklab(c)
    return min(NC_LAB, key=lambda n: math.dist(o, n[1]))[0]


def de(nom):
    return ("de l’" if nom[0].lower() in "aeiouyéèh" else "du ") + nom


def le(nom):
    return ("l’" if nom[0].lower() in "aeiouyéèh" else "le ") + nom


assert de("or") == "de l’or" and le("ambre") == "l’ambre" and le("bleu ciel") == "le bleu ciel"


def nombre(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "\u202f").replace(".", ",")
    return s[:-2] if d == 1 and s.endswith(",0") else s


def duree_fr(s):
    if s < 60:
        return f"{nombre(s, 1 if s < 10 else 0)} s"
    if s < 3600:
        return f"{int(s // 60)} min {int(round(s % 60)):02d} s"
    return f"{int(s // 3600)} h {int(s % 3600 // 60):02d} min"


def mmss(s):
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


assert duree_fr(4.24) == "4,2 s" and duree_fr(131) == "2 min 11 s" and nombre(1771, 0) == "1\u202f771" and mmss(4596) == "1:16:36"



# ------------------------------------------------------------------------------------------------ clips
def lire_lectures():
    r = {}
    for l in LECTURES.strip().splitlines():
        n, p, s = l.split("|")
        r[int(n)] = (p.strip(), s.strip())
    return r


def famille_de(v):
    if v["C"] < 0.02:
        return 0
    if v["L"] < 0.3:
        return 1
    if v["b"] > 0.025:
        return 2
    if v["b"] < -0.005:
        return 3
    return 4


def lire_clips():
    chemin = os.path.join(medias.CACHE, "videos.json")
    assert os.path.isfile(chemin), "cache absent : lancer python _site/videos.py"
    vids = json.load(open(chemin, encoding="utf-8"))
    sondes, an = medias.lire_json("sondes.json", {}), medias.lire_json("analyses.json", {})
    lec = lire_lectures()
    assert len(lec) == len(vids), f"{len(lec)} lectures pour {len(vids)} clips"
    clips = []
    for k, rel in enumerate(sorted(vids)):
        v = vids[rel]
        num = v["num"]
        assert num == k + 1
        par, scene = lec[num]
        e = an[rel]["empreinte"]
        tri = sorted(v["c"], key=lambda c: -chroma(hx(c)))
        mp3 = rel[:-4] + ".mp3"
        clips.append({"k": k, "num": num, "id": f"i{num}", "rel": rel, "mp3": mp3 if mp3 in sondes else None, "fichier": f"clip-{num:02d}.html",
                      "poster": f"_site/miniatures/clip-{num:02d}.jpg", "planche": f"_site/miniatures/planche-{num:02d}.jpg",
                      "c": v["c"], "vif": tri[0], "autre": tri[1], "L": v["L"], "Lsd": v["Lsd"], "C": v["C"], "Cp": v["Cp"], "a": v["a"], "b": v["b"],
                      "courbe": v["courbe"], "duree": v["duree"], "w": v["w"], "h": v["h"], "paroles": par, "scene": scene,
                      "nom": par or scene[0].upper() + scene[1:], "famille": famille_de(v), "strate": k * len(PHASES) // len(vids),
                      "bandes": np.array(e["bandes"]), "reg": float((np.array(e["bandes"]) * np.arange(16)).sum() / (sum(e["bandes"]) or 1)),
                      "rms": e["rms_db"], "plat": e["platitude"], "pics": an[rel]["pics"], "cache": sondes[rel]["id"], "voix": f"v{num}"})
    return clips


def carte(clips):
    """ACP de l'empreinte de chaque clip → 2 axes ; 3 cousins = plus proches voisins sur 12 axes.
    Empreinte : courbe de clarté sur 10 instants, clarté, contraste, chroma, OKLab moyen, 3 couleurs dominantes, 16 bandes du son, durée."""
    X = []
    for c in clips:
        lab = [x * 1.5 for col in c["c"] for x in oklab(hx(col))]
        b = np.sqrt(c["bandes"] / (c["bandes"].max() + 1e-9))
        X.append([x * 2 for x in c["courbe"]] + [c["L"] * 2, c["Lsd"] * 3, c["C"] * 8, c["Cp"] * 3, c["a"] * 8, c["b"] * 8]
                 + lab + list(b * 0.5) + [math.log(c["duree"]) / 2])
    X = np.array(X, dtype=np.float64)
    X -= X.mean(0)
    U, sv, Vt = np.linalg.svd(X, full_matrices=False)
    P = X @ Vt[:12].T
    xy = P[:, :2] / np.abs(P[:, :2]).max(0)
    var = sv ** 2 / (sv ** 2).sum()
    traits = {("image sombre", "image claire"): [c["L"] for c in clips], ("noir et blanc", "couleur"): [c["C"] for c in clips],
              ("lumière froide", "lumière chaude"): [c["b"] for c in clips], ("clip court", "clip long"): [c["duree"] for c in clips],
              ("image égale", "image contrastée"): [c["Lsd"] for c in clips], ("son grave", "son aigu"): [c["reg"] for c in clips]}
    carte.axes = []
    for ax in (0, 1):
        r = {k: float(np.corrcoef(xy[:, ax], v)[0, 1]) for k, v in traits.items()}
        k = max(r, key=lambda k: abs(r[k]))
        carte.axes.append(k if r[k] > 0 else k[::-1])
    n2 = (P ** 2).sum(1)
    D = n2[:, None] + n2[None, :] - 2 * P @ P.T
    np.fill_diagonal(D, np.inf)
    for k, c in enumerate(clips):
        v = np.argpartition(D[k], 3)[:3]
        c["cousins"] = [int(j) for j in v[np.argsort(D[k, v])]]
        c["x"], c["y"] = int(round((xy[k, 0] + 1) * 500)), int(round((xy[k, 1] + 1) * 500))
    return float(var[0] + var[1])


# ------------------------------------------------------------------------------------------------ chansons et musiques
RE_GUID = re.compile(r"^[0-9A-Fa-f+\-]{24,}$")


def lire_sons(clips):
    sondes = medias.lire_json("sondes.json", {})
    analyses = medias.lire_json("analyses.json", {})
    assert sondes and len(analyses) == len(sondes), "cache incomplet : lancer python _site/medias.py sondes puis analyses"
    par_mp3 = {c["mp3"]: c for c in clips if c["mp3"]}
    def rang(rel):   # chansons des clips (ordre des clips), puis Mp3_Delune, puis musique/
        if rel in par_mp3:
            return (0, par_mp3[rel]["num"], "")
        return (1 if rel.startswith("Mp3_Delune/") else 2, 0, nom_musique(rel).lower())
    sons = []
    for rel in sorted((r for r in sondes if not r.lower().endswith(".mp4")), key=rang):
        s, a = sondes[rel], analyses[rel]
        e = a["empreinte"]
        b = np.array(e["bandes"])
        t = s["tags"]
        artiste = re.sub(r"\s*-\s*Topic$", "", t.get("artist") or "").strip() or None
        titre = "".join(ch for ch in (t.get("title") or "") if ord(ch) < 0x1F000).strip()
        c = par_mp3.get(rel)
        if c:
            nom, artiste = f"n° {c['num']:02d} · {c['nom']}", "Emma Delune"
        elif rel.startswith("Mp3_Delune/"):
            nom, artiste = "Emma Delune · morceau " + re.sub(r"\D", "", os.path.basename(rel)), "Emma Delune"
        else:
            nom = nom_musique(rel)
        if RE_GUID.match(titre) or (titre and titre.lower() == nom.lower()):
            titre = ""
        sons.append({"id": f"m{len(sons) + 1}", "cache": s["id"], "rel": rel, "nom": nom, "artiste": artiste, "titre": titre or None,
                     "clip": c["k"] if c else None, "duree": e["duree"] or s["duree"], "poids": s["poids"], "bandes": b,
                     "reg": float((b * np.arange(16)).sum() / (b.sum() or 1)), "pic": int(b.argmax()), "plat": e["platitude"], "rms": e["rms_db"], "pics": a["pics"]})
    for s in sons:   # couleur spectrale : teinte = registre, chroma = tonalité, clarté = intensité
        teinte = lambda idx: 25 + max(0.0, min(1.0, (idx - 2) / 12)) * 285
        ton = max(0.0, min(1.0, 1 - math.sqrt(max(s["plat"], 0)) / 0.6))
        L = 0.6 + 0.2 * max(0.0, min(1.0, (s["rms"] + 40) / 30))
        C = 0.05 + 0.13 * ton
        h1, h2 = teinte(s["reg"]), teinte(s["pic"])
        if abs(h1 - h2) < 30:
            h2 = h1 + (60 if h1 < 200 else -60)
        s["c1"], s["c2"] = hexa(oklch_rgb(L, C, h1)), hexa(oklch_rgb(L - 0.08, C * 0.9, h2))
        s["flocon"] = [round(float(x), 3) for x in np.sqrt(s["bandes"] / (s["bandes"].max() + 1e-9))]
        if s["clip"] is None:   # le clip accordé : la couleur d'image la plus proche de la couleur spectrale
            s["clip"] = min(clips, key=lambda c: dist(hx(c["vif"]), hx(s["c1"])))["k"]
    return sons


def nom_musique(rel):
    b = os.path.splitext(os.path.basename(rel))[0]
    b = re.sub(r"^0\s+", "", b)                     # « 0 A les mots » : le 0 ne sert qu'au classement
    return re.sub(r"\s*\(\d+kbit_\w+\)$", "", b).strip()


# ------------------------------------------------------------------------------------------------ ambiances (thèmes)
AURORE = 0.16    # voile du moteur de lumière / de l'aurore au fond de page
VERRE = 0.12     # transparence des panneaux de verre


def lum_np(rgb):
    v = rgb / 255
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return v @ np.array([0.2126, 0.7152, 0.0722])


def lums(fonds, T=None):
    """Luminances triées (dédoublonnées) des fonds fixes + des voiles de lumière et de verre teintés par chaque couleur de T."""
    L = [lum(f) for f in fonds]
    if T is not None:
        f, c = np.array(fonds[0], float), np.array(fonds[1], float)
        L += lum_np(f * (1 - AURORE) + T * AURORE).tolist() + lum_np(c * (1 - VERRE) + T * VERRE).tolist()
    return sorted(set(round(x, 7) for x in L))


def pire(c, L):
    """Ratio minimal de c contre une liste triée de luminances de fond (le pire fond est celui de luminance la plus proche)."""
    lc = lum(c)
    i = bisect.bisect(L, lc)
    return min((max(lc, l) + 0.05) / (min(lc, l) + 0.05) for l in L[max(0, i - 1):i + 1])


def ajuster(c, L, cible, sens):
    h, l, s = vers_hls(c)
    for _ in range(120):
        col = hls(h, l, s)
        if pire(col, L) >= cible:
            return col
        l = min(1.0, max(0.0, l + 0.01 * sens))
    col = (255, 255, 255) if sens > 0 else (0, 0, 0)
    assert pire(col, L) >= cible, (hexa(c), cible)
    return col


def ambiance(c1, c2, T, fond_nuit=None):
    if chroma(c2) > chroma(c1):
        c1, c2 = c2, c1
    h0, _, s0 = vers_hls(c1)
    res = {}
    for mode in ("jour", "nuit"):
        if mode == "nuit":   # nef au crépuscule (fond imposé par une palette : son « fond nuit »)
            fond, carte_, sens = hls(h0, 0.065, min(s0, 0.55)), hls(h0, 0.12, min(s0, 0.45)), +1
            if fond_nuit:
                fond = hx(fond_nuit)
                carte_ = mix(mix(fond, (255, 255, 255), 0.06), c1, 0.08)
            texte0, bord0 = hls(h0, 0.93, 0.35), hls(h0, 0.5, 0.3)
        else:                # verrière en plein jour
            fond, carte_, sens = hls(h0, 0.95, min(s0, 0.55)), hls(h0, 0.985, 0.5), -1
            texte0, bord0 = hls(h0, 0.13, 0.5), hls(h0, 0.5, 0.3)
        L = lums([fond, carte_], T)
        texte = ajuster(texte0, L, 7.0, sens)
        a1 = ajuster(c1, L, 4.8, sens)
        a2 = ajuster(c2, L, 3.3, sens)
        Lb = lums([fond, carte_])
        bord = ajuster(bord0, Lb, 3.0, sens)
        res[mode] = [hexa(x) for x in (fond, carte_, texte, a1, a2, bord)]
        res[mode + "_min"] = {"texte": pire(texte, L), "accent1": pire(a1, L), "accent2": pire(a2, L),
                              "bordure": pire(bord, Lb), "fond/accent1": ratio(fond, a1)}
    return res



def graines(clips):
    """Graines tirées des couleurs les plus vives des clips (point le plus éloigné en OKLab), rangées par teinte.
    Le contenu est peu saturé (24 clips en noir et blanc) : seuil de chroma bas, et repli Annexe A s'il en sort moins de 8."""
    cand = [c for c in clips if 0.035 <= chroma(hx(c["vif"])) and 0.3 <= oklab(hx(c["vif"]))[0] <= 0.9]
    if len(cand) < 8:
        return []
    pts = np.array([oklab(hx(c["vif"])) + tuple(0.5 * x for x in oklab(hx(c["autre"]))) for c in cand])
    depart = int(np.argmax([chroma(hx(c["vif"])) for c in cand]))
    choix, d = [depart], np.full(len(cand), np.inf)
    while len(choix) < min(NB_GRAINES, len(cand)):
        d = np.minimum(d, np.linalg.norm(pts - pts[choix[-1]], axis=1))
        choix.append(int(d.argmax()))
    g = [cand[k] for k in choix]
    g.sort(key=lambda c: (vers_hls(hx(c["vif"]))[0] * 360 - 20) % 360)
    return g


def palettes(T):
    res = {}
    for slug, nom, cs, fn in PALETTES:
        tri = sorted(cs, key=lambda c: -chroma(hx(c)))
        res[slug] = {"n": f"Palette {nom}", "g": cs, "a": ambiance(hx(tri[0]), hx(tri[1]), T, fn), "p": 1}
    return res


def nom_graine(c):
    return f"{nom_couleur(hx(c['vif'])).capitalize()} · clip n° {c['num']}"


def strates_graines(clips, grs):
    """Chaque clip coloré vote pour sa graine la plus proche ; la phase prend la graine la plus caractéristique (caméléon)."""
    G = np.array([oklab(hx(g["vif"])) for g in grs])
    votes = {}
    for c in clips:
        if chroma(hx(c["vif"])) < 0.035:
            continue
        k = int(np.argmin(np.linalg.norm(G - np.array(oklab(hx(c["vif"]))), axis=1)))
        votes.setdefault(c["strate"], {}).setdefault(k, 0)
        votes[c["strate"]][k] += 1
    total = {}
    for v in votes.values():
        for k, n in v.items():
            total[k] = total.get(k, 0) + n
    N = sum(total.values()) or 1
    res = []
    for s in range(len(STRATES)):
        n_s = sum(votes.get(s, {}).values()) or 1
        v = sorted(votes.get(s, {0: 1}).items(), key=lambda x: -(x[1] * x[1] * N / (n_s * total.get(x[0], 1))))
        res.append([grs[k]["id"] for k, _ in v[:3]])
    return res


# ------------------------------------------------------------------------------------------------ spectres (paquets chargés à la demande)
def paquets(pistes):
    """Un paquet par piste : les chansons (id m…) puis le son de chaque clip (id v…, l'éclipse sonore)."""
    dossier = os.path.join(SITE, "spectres")
    os.makedirs(dossier, exist_ok=True)
    actuels = set()
    for k, s in enumerate(pistes):
        sp = open(os.path.join(medias.CACHE, "spectres", s["cache"] + ".b64"), encoding="ascii").read()
        pics = base64.b64encode(bytes(min(255, round(v * 255)) for v in s["pics"])).decode("ascii")
        nom = f"p{k:03d}.js"
        cle = s.get("voix") or s["id"]
        ecrire(os.path.join(dossier, nom), "/* Généré par generer.py — spectre (20 trames/s × 16 bandes, base64) et onde. Chargé à la demande par <script>. */\n"
               f'(window.SPECTRES=window.SPECTRES||{{}});window.SPECTRES["{cle}"]={{"i":20,"b":16,"d":"{sp}","p":"{pics}"}};\n')
        s["pack"] = k
        actuels.add(nom)
    for f in os.listdir(dossier):
        if f.endswith(".js") and f not in actuels:
            os.remove(os.path.join(dossier, f))
    return len(actuels), sum(os.path.getsize(os.path.join(dossier, f)) for f in actuels)


# ------------------------------------------------------------------------------------------------ HTML commun
E = html.escape
EXT = """<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>"""
SOCIAL = """<nav class="social-menu" aria-label="Réseaux sociaux">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>"""


def bouton_dock(ident, glyphe, lib, extra=""):
    return (f'<button id="{ident}" class="dock-btn" type="button"{extra}><span class="dock-ico" aria-hidden="true">'
            f'<span class="glyphe">{glyphe}</span></span><span class="dock-lib">{lib}</span></button>')


def dock(R):
    """Barre de commandes fixée en haut ; ordre imposé (prompt §8-D) : Accueil, Police, Thèmes, Musique, puis Console, Hasard, Spectacle."""
    b = [f'<a id="btn-accueil" class="dock-btn" href="{R}index.html" aria-label="Accueil"><span class="dock-ico" aria-hidden="true"><span class="glyphe">⌂</span></span><span class="dock-lib">Accueil</span></a>',
         '<button id="btn-police" class="dock-btn" type="button" aria-label="Changer de police"><span class="dock-ico" aria-hidden="true"><span class="glyphe glyphe-police">Aa</span></span><span class="dock-lib">Didone</span></button>',
         bouton_dock("btn-ambiances", "◐", "Thèmes", ' aria-haspopup="dialog" aria-expanded="false" aria-label="Thèmes : ouvrir la roue des thèmes"'),
         '<button id="btn-musique" class="dock-btn" type="button" aria-label="Musique : ouvrir le lecteur en fenêtre"><span class="dock-ico" aria-hidden="true"><i class="eq"><b></b><b></b><b></b></i><span class="glyphe">♫</span></span><span class="dock-lib">Musique</span></button>',
         bouton_dock("btn-console", "⌘", "Console", ' aria-haspopup="dialog" aria-expanded="false" aria-label="Console de bord (Ctrl+K)" aria-keyshortcuts="Control+K /"'),
         bouton_dock("btn-hasard", "⚄", "Hasard", ' aria-label="Un clip au hasard"'),
         bouton_dock("btn-spectacle", "✺", "Spectacle", ' aria-haspopup="dialog" aria-label="Spectacle : les clips en plein écran"'),
         f'<a id="btn-suite" class="dock-btn" href="{R}pages/suite.html" aria-label="Vidéos à la suite"><span class="dock-ico" aria-hidden="true"><span class="glyphe">▶</span></span><span class="dock-lib">À la suite</span></a>']
    return '<div class="dock" role="toolbar" aria-label="Outils du site">\n  ' + "\n  ".join(b) + "\n</div>"


def page(titre, desc, R, B, corps, attrs="", lecteur=False, classe="", scripts=""):
    corps = corps.replace("« ", "«\u00a0").replace(" »", "\u00a0»").replace(" · ", " ·\u00a0")  # jamais de « ou de · orphelin en bout de ligne
    tete = f"""<!DOCTYPE html>
<html lang="fr" data-racine="{R}" data-bureau="{B}"{attrs}{' data-lecteur' if lecteur else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titre)}</title>
<meta name="description" content="{E(desc)}">
{EXT}
<!-- Nos fichiers APRÈS les externes : ils ont le dernier mot. capacites.js et ambiances.js sont synchrones (radar, anti-flash) -->
<script src="{R}_site/capacites.js"></script>
<script src="{R}_site/ambiances.js"></script>
<link rel="stylesheet" href="{R}_site/site.css">
<script src="{B}11111111/_Bibliotheque_Sites/sites.js" defer></script>
<script src="{R}_site/donnees.js" defer></script>
<script src="{R}_site/site.js" defer></script>"""
    if lecteur:
        return tete + f'\n</head>\n<body class="{classe}">\n{corps}\n</body>\n</html>\n'
    return tete + f"""
<script src="{R}_site/effets.js" defer></script>
<script src="{R}_site/lumiere.js" defer></script>{scripts}
</head>
<body class="{classe}">
<a class="saut" href="#contenu">Aller au contenu</a>
{dock(R)}
{SOCIAL}
<header class="ancre-menu"></header>
<canvas id="lumiere" aria-hidden="true"></canvas>
<div id="aurore" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div id="barre-lecture" aria-hidden="true"></div>
<svg class="filtres" width="0" height="0" aria-hidden="true" focusable="false"><filter id="chaleur"><feTurbulence type="fractalNoise" baseFrequency=".02 .06" numOctaves="2" seed="3"><animate attributeName="baseFrequency" dur="7s" values=".02 .06;.026 .09;.02 .06" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" scale="1.5"/></filter><filter id="verre" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".008 .013" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="22" xChannelSelector="R" yChannelSelector="G"/></filter></svg>
{corps}
<footer class="ruban" aria-label="Ruban des lunes : tous les clips"></footer>
</body>
</html>
"""


def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


GLYPHES = "☾☽◐◑◒◓●○✦"   # phases de lune du décodage des titres


def graphemes(texte):
    out = []
    for ch in texte:
        if out and unicodedata.category(ch).startswith("M"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def titre_cinetique(texte, balise="h1", ident="titre-site"):
    """Lettres groupées par mot (la ligne ne se coupe qu'entre deux mots) ; data-g = éclat de verre (calque ::before)."""
    i, mots = 0, []
    for mot in texte.split(" "):
        g = graphemes(mot)
        mots.append('<span class="mot">' + "".join(
            f'<span class="l" style="--i:{i + k}" data-g="{GLYPHES[(i + k) * 7 % len(GLYPHES)]}">{E(ch)}</span>' for k, ch in enumerate(g)) + "</span>")
        i += len(g) + 1
    return f'<{balise} id="{ident}" class="titre-cinetique" aria-label="{E(texte)}"><span aria-hidden="true">{" ".join(mots)}</span></{balise}>'



def fil(R, *etapes):
    t = f'<nav class="fil" aria-label="Fil d’Ariane"><a href="{R}index.html">Accueil</a>'
    for nom, lien in etapes:
        t += '<span aria-hidden="true"> › </span>' + (f'<a href="{lien}">{E(nom)}</a>' if lien else f'<span aria-current="page">{E(nom)}</span>')
    return t + "</nav>"



def ombre_lune(f):
    """Chemin SVG (cercle de rayon 50 centré en 50,50) de la part d'ombre d'une lune à la fraction f de sa lunaison (0 = nouvelle, 0,5 = pleine)."""
    rx = 50 * abs(math.cos(2 * math.pi * f))
    if f < 0.5:   # croissante : lumière à droite, ombre à gauche
        return f"M50 0A50 50 0 0 0 50 100A{rx:.1f} 50 0 0 {0 if f < 0.25 else 1} 50 0Z"
    return f"M50 0A50 50 0 0 1 50 100A{rx:.1f} 50 0 0 {1 if f > 0.75 else 0} 50 0Z"


assert ombre_lune(0.5) == "M50 0A50 50 0 0 1 50 100A50.0 50 0 0 0 50 0Z" and "A0.0" in ombre_lune(0.25)   # pleine : ombre nulle ; quartier : terminateur droit


def fraction(c, n):
    return (c["k"] + 0.5) / n


def lune(c, R, n, taille=96):
    return (f'<a class="lune" href="{R}pages/{c["fichier"]}" style="--c1:{c["c"][0]};--c2:{c["vif"]}" aria-label="n° {c["num"]} · {E(c["nom"])} · {mmss(c["duree"])}">'
            f'<img src="{R}{c["poster"]}" alt="" width="{taille}" height="{taille}" loading="lazy" decoding="async">'
            f'<svg class="lune-ombre" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><path d="{ombre_lune(fraction(c, n))}"/></svg>'
            f'<span class="lune-num" aria-hidden="true">{c["num"]:02d}</span></a>')


def carte_clip(c, R, k):
    c1, c2, c3 = c["c"]
    return f"""<article class="icone revele" id="{c['id']}" data-i="{c['k']}" style="--c1:{c1};--c2:{c2};--c3:{c3};--i:{k % 10}">
  <a class="icone-fig" href="{R}pages/{c['fichier']}" data-sillage="{c['k']}" aria-label="Voir le clip n° {c['num']} « {E(c['nom'])} »"><img src="{R}{c['poster']}" alt="" width="288" height="512" loading="lazy" decoding="async"><span class="sillage-temps" aria-hidden="true"></span></a>
  <h3 class="icone-nom"><a href="{R}pages/{c['fichier']}">{E(c['nom'])}</a></h3>
  <p class="icone-meta"><span>n°\u00a0{c['num']}</span> ·\u00a0<span>{mmss(c['duree'])}</span> ·\u00a0<span>{E(FAMILLES[c['famille']][1])}</span></p>
</article>"""


def decrire(c, clips, sons):
    noms = []
    for col in c["c"]:
        n = nom_couleur(hx(col))
        if n not in noms:
            noms.append(n)
    teintes = ", ".join(le(n) for n in noms[:-1]) + " et " + le(noms[-1]) if len(noms) > 1 else le(noms[0])
    clarte = "claire" if c["L"] > 0.6 else "sombre" if c["L"] < 0.35 else "de clarté moyenne"
    vive = "sans couleur" if c["C"] < 0.02 else "aux couleurs douces" if c["C"] < 0.05 else "aux couleurs franches"
    contraste = "très contrastée" if c["Lsd"] > 0.25 else "contrastée" if c["Lsd"] > 0.17 else "égale"
    reg = "grave" if c["reg"] < 4.5 else "médium" if c["reg"] < 6.5 else "brillant"
    t = (f"Clip n° {c['num']} d’Emma Delune, {duree_fr(c['duree'])} en {c['w']} × {c['h']} ({'vertical' if c['h'] > c['w'] else 'horizontal'}). "
         f"On la voit {c['scene']}. Image {clarte}, {contraste}, {vive}, dominée par {teintes} (famille « {FAMILLES[c['famille']][1]} »). "
         f"Son au registre {reg}, niveau moyen {nombre(c['rms'], 0)} dB.")
    if c["paroles"]:
        t += f" Au premier dixième, les paroles affichées disent « {c['paroles']} »."
    return t


def page_accueil(clips, sons, titre, total):
    R, B = "", "../"
    n = len(clips)
    phases = ""
    for p, (slug, nom) in enumerate(PHASES):
        lot = [c for c in clips if c["strate"] == p]
        f = (p + 0.5) / len(PHASES)
        phases += (f'<li class="phase revele" id="phase-{p + 1}"><h3 class="phase-nom"><svg class="phase-ico" viewBox="0 0 100 100" aria-hidden="true" focusable="false">'
                   f'<circle cx="50" cy="50" r="48"/><path d="{ombre_lune(f)}"/></svg>{E(nom)} <small>n° {lot[0]["num"]} à {lot[-1]["num"]}</small></h3>'
                   f'<ul class="lunes">{"".join("<li>" + lune(c, R, n) + "</li>" for c in lot)}</ul></li>')
    salles = [("carte.html", "✦", "La carte des empreintes", f"{n} clips rangés par ressemblance"),
              ("ecoute.html", "◎", "La salle d’écoute", f"{len(sons)} chansons et musiques, onde et spectre"),
              ("suite.html", "▶", "Vidéos à la suite", f"les {n} clips l’un après l’autre ({duree_fr(total)})")]
    salles_h = "".join(f'<li><a class="porte" href="pages/{f}"><span class="porte-ico" aria-hidden="true">{g}</span><span class="porte-nom">{E(t)}</span><span class="porte-desc">{E(d)}</span></a></li>' for f, g, t, d in salles)
    nb = sum(1 for c in clips if c["famille"] == 0)
    corps = f"""<main id="contenu" class="accueil">
<section class="hero" aria-labelledby="titre-site">
  <p class="sur-titre">An 2076 · face cachée de la Lune · station d’écoute</p>
  {titre_cinetique("Sélénophone")}
  <div class="triplet">
    <ul class="chiffres" aria-label="Les clips en chiffres">
      <li><b data-compte="{n}">{n}</b><span>clips</span></li>
      <li><b data-compte="{round(total / 60)}">{round(total / 60)}</b><span>minutes d’images</span></li>
    </ul>
    <div class="hero-bloc" aria-hidden="true">
      <div class="hublot" id="zone-plaque"><img id="hero-icone" alt="" src="" width="288" height="512" hidden><span class="hublot-ombre"></span><span class="bloc-reflet"></span></div>
      <span class="bloc-etiquette"></span>
    </div>
    <ul class="chiffres" aria-label="La station en chiffres">
      <li><b data-compte="{len(sons)}">{len(sons)}</b><span>chansons</span></li>
      <li><b data-compte="{len(PHASES)}">{len(PHASES)}</b><span>phases</span></li>
    </ul>
  </div>
  <p class="sous-titre"><strong>Emma Delune</strong> chante au micro du Sélénophone, le studio creusé dans le régolithe de la face cachée.
  {n} clips courts, des paroles à l’image, {nb} en noir et blanc : la Terre les reçoit une lune après l’autre.</p>
  <div class="actions">
    <a class="bouton bouton-plein" href="#calendrier">Entrer dans le calendrier</a>
    <a class="bouton" href="pages/suite.html">▶ Vidéos à la suite</a>
  </div>
</section>

<section class="presentation panneau revele" aria-labelledby="t-presentation">
  <h2 id="t-presentation" class="titre-section">La station en trois gestes</h2>
  <ol class="lecons">
    <li><h3>Les lunes</h3><p>Chaque clip est une lune du calendrier, à sa place dans une lunaison de huit phases. Sur le mur, passez le pointeur
    sur une affiche (ou les flèches ← → au clavier) : le <strong>sillage</strong> fait défiler dix instants du clip.</p></li>
    <li><h3>L’éclipse sonore</h3><p>Dans une fiche, la lune est peinte avec l’image du clip qui joue ; l’ombre de la Terre suit le niveau du son
    et la couronne ses seize bandes de fréquence, mesurées sur le vrai son.</p></li>
    <li><h3>La console</h3><p>Toujours en haut : ⌂ accueil, Aa police, ◐ thèmes, ♫ lecteur en fenêtre, ⌘ console
    (<kbd>Ctrl</kbd>+<kbd>K</kbd> ou <kbd>/</kbd>), ⚄ un clip au hasard, ✺ spectacle, ▶ vidéos à la suite.</p></li>
  </ol>
</section>

<section id="calendrier" class="calendrier panneau revele" aria-labelledby="t-calendrier">
  <h2 id="t-calendrier" class="titre-section">Le calendrier des phases</h2>
  <p class="intro">{n} clips, {n} lunes, dans l’ordre de leurs dossiers : huit phases de onze, de la nouvelle lune au dernier croissant.
  Faites défiler : chaque lune sort de la nuit jusqu’à sa phase. Le numéro donne la place du clip.</p>
  <ol class="phases">{phases}</ol>
</section>

<section class="du-jour panneau revele" aria-labelledby="t-jour">
  <h2 id="t-jour" class="titre-section">La lune du jour</h2>
  <div id="icone-du-jour" class="jour-carte"></div>
</section>

<section class="salles panneau revele" aria-labelledby="t-portes">
  <h2 id="t-portes" class="titre-section">Les salles de la station</h2>
  <ul class="portes">{salles_h}</ul>
</section>

<section id="mur" class="mur-section" aria-labelledby="t-mur">
  <h2 id="t-mur" class="titre-section">Le mur des affiches</h2>
  <div class="mur-outils panneau">
    <div class="filtres" role="group" aria-label="Familles de lumière"></div>
    <div class="mur-champs">
      <label class="champ">Rechercher <input id="mur-recherche" type="search" autocomplete="off" placeholder="paroles, scène, n° ou #couleur"></label>
      <label class="champ">Phase <select id="mur-strate"><option value="-1">toutes</option>{''.join(f'<option value="{k}">{E(p[1])}</option>' for k, p in enumerate(PHASES))}</select></label>
      <label class="champ">Trier <select id="mur-tri">
        <option value="num">par numéro</option><option value="nom">par paroles</option><option value="clair">du plus clair</option>
        <option value="sombre">du plus sombre</option><option value="vif">du plus coloré</option><option value="couleur">par couleur proche</option>
        <option value="pieces">du plus long</option><option value="plein">du plus contrasté</option>
      </select></label>
      <label class="champ champ-couleur">Couleur <input id="mur-couleur" type="color" value="#c8783a"></label>
      <button type="button" class="mini" id="mur-pipette" hidden>⌖ Prélever à l’écran</button>
    </div>
  </div>
  <p class="mur-compte" aria-live="polite"></p>
  <div class="mur" id="mur-grille"></div>
  <p class="mur-plus"><button type="button" class="bouton" id="mur-plus">Afficher 120 clips de plus</button></p>
</section>
</main>"""
    ecrire(os.path.join(RACINE, "index.html"),
           page(titre, f"Les {n} clips d’Emma Delune et {len(sons)} chansons, dans une station d’écoute lunaire de 2076.", R, B, corps,
                ' data-page="accueil"', classe="page-accueil"))


def piste(m, R, clips, k, titre_h="h2"):
    c = clips[m["clip"]]
    pics = "".join("0123456789abcdefghijklmnopqrstuvwxyz"[min(35, round(x * 35))] for x in m["pics"])
    meta = f'<span class="duree">{mmss(m["duree"])}</span> · {nombre(m["poids"] / 1e6)} Mo' + (f" · {E(m['artiste'])}" if m["artiste"] else "")
    orig = f'<p class="piste-orig">Titre d’origine : « {E(m["titre"])} »</p>' if m["titre"] else ""
    lien = "Clip" if c["mp3"] == m["rel"] else "Clip accordé (couleur la plus proche)"
    return f"""<article class="piste revele" id="{m['id']}" data-son="{m['id']}" style="--i:{k % 10};--c1:{m['c1']};--c2:{m['c2']}">
  <div class="disque" aria-hidden="true"><canvas width="160" height="160"></canvas><span class="disque-etiquette"></span></div>
  <div class="piste-corps">
    <{titre_h} class="piste-titre">{E(m['nom'])}</{titre_h}>
    <p class="piste-meta">{meta}</p>{orig}
    <p class="piste-vitre">{lien} : <a href="{R}pages/{c['fichier']}"><img src="{R}{c['poster']}" alt="" width="28" height="50" loading="lazy">n° {c['num']} · {E(c['nom'])}</a></p>
    <div class="onde onde-cliquable" data-pics="{pics}" role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-label="Position dans « {E(m['nom'])} » : cliquez sur l’onde ou flèches ← →"></div>
    <div class="piste-commandes"><button type="button" class="son-jouer piste-jouer" aria-label="Écouter « {E(m['nom'])} »"><span aria-hidden="true">▶</span></button><span class="piste-temps">0:00 / {mmss(m["duree"])}</span></div>
    <audio preload="none" data-son="{m['id']}" src="{R}{quote(m['rel'])}"></audio>
  </div>
</article>"""


def page_fiche(c, clips, sons):
    R, B = "../", "../../"
    n = len(clips)
    p = PHASES[c["strate"]]
    chanson = next((m for m in sons if m["rel"] == c["mp3"]), None)
    poses = "".join(f'<li><button type="button" class="chrono-pose" data-t="{(k + 0.5) / 10 * c["duree"]:.2f}" style="--k:{k}" aria-label="Aller à {mmss((k + 0.5) / 10 * c["duree"])}">'
                    f'<span class="chrono-img"></span><span class="chrono-t">{mmss((k + 0.5) / 10 * c["duree"])}</span></button></li>' for k in range(10))
    cous = "".join(carte_clip(clips[j], R, k) for k, j in enumerate(c["cousins"]))
    av, ap = clips[(c["k"] - 1) % n], clips[(c["k"] + 1) % n]
    puces = (f'<li><span class="puce">⏱ {mmss(c["duree"])}</span></li><li><span class="puce">▭ {c["w"]} × {c["h"]}</span></li>'
             f'<li><a class="puce" href="{R}index.html?famille={FAMILLES[c["famille"]][0]}#mur">◐ {E(FAMILLES[c["famille"]][1])}</a></li>'
             + "".join(f'<li><span class="puce puce-couleur" style="--p:{col}">{E(nom_couleur(hx(col)))} {col}</span></li>' for col in c["c"]))
    titre_h1 = f"« {c['paroles']} »" if c["paroles"] else c["nom"]
    corps = f"""<main id="contenu" class="fiche">
{fil(R, (p[1], f"{R}index.html#phase-{c['strate'] + 1}"), (f"Clip n° {c['num']}", None))}
<article class="fiche-clip" style="--c1:{c['c'][0]};--c2:{c['c'][1]};--c3:{c['c'][2]}">
  <div class="fiche-scene">
    <div class="ecran"><video id="video" controls preload="none" playsinline poster="{R}{c['poster']}" width="{c['w']}" height="{c['h']}" src="{R}{quote(c['rel'])}" data-voix="{c['voix']}" aria-label="Clip n° {c['num']} d’Emma Delune"></video></div>
    <figure class="eclipse">
      <canvas id="eclipse" width="360" height="360" role="img" aria-label="Éclipse sonore : la lune peinte avec l’image du clip ; l’ombre de la Terre suit le niveau du son, la couronne ses seize bandes"></canvas>
      <figcaption>Éclipse sonore · <span id="eclipse-etat">lancez le clip</span></figcaption>
    </figure>
  </div>
  <div class="fiche-infos panneau">
    <p class="sur-titre">Clip n° {c['num']} · {E(p[1])}</p>
    {titre_cinetique(titre_h1, "h1", "titre-clip")}
    <ul class="puces">{puces}</ul>
    <p class="fiche-desc">{E(decrire(c, clips, sons))}</p>
    <div class="actions fiche-actions"><button type="button" class="bouton bouton-plein" id="clip-jouer">▶ Lire le clip</button><a class="bouton" href="suite.html#n{c['num']}">▶ Vidéos à la suite depuis ici</a></div>
  </div>
</article>
<section class="sillage-section panneau revele" aria-labelledby="t-sillage">
  <h2 id="t-sillage" class="titre-section">Le sillage temporel</h2>
  <p class="intro">Dix instants du clip, pris à intervalles égaux : un clic vous place à cet instant.</p>
  <ol class="chrono" style="--planche:url('{R}{c['planche']}')">{poses}</ol>
</section>
{'<section class="chanson panneau revele" aria-labelledby="t-chanson"><h2 id="t-chanson" class="titre-section">La chanson du clip</h2><div class="pistes">' + piste(chanson, R, clips, 0, "h3") + '</div></section>' if chanson else ''}
<section class="cousins-section panneau revele" aria-labelledby="t-cousins">
  <h2 id="t-cousins" class="titre-section">Ses lunes voisines</h2>
  <p class="intro">Les trois clips dont l’empreinte (lumière, couleurs, son, durée) est la plus proche, d’après la <a href="carte.html">carte</a>.</p>
  <div class="mur cousins-mur">{cous}</div>
</section>
<nav class="voisins" aria-label="Clips précédent et suivant"><a class="bouton" href="{av['fichier']}" rel="prev">← n° {av['num']} · {E(av['nom'][:28])}</a><a class="bouton" href="{ap['fichier']}" rel="next">n° {ap['num']} · {E(ap['nom'][:28])} →</a></nav>
</main>"""
    ecrire(os.path.join(PAGES, c["fichier"]),
           page(f"{titre_h1} · clip n° {c['num']} · Sélénophone", f"Clip n° {c['num']} d’Emma Delune : {c['scene']}.", R, B, corps,
                f' data-page="fiche" data-icone-page="{c["k"]}" data-famille="{PHASES[c["strate"]][0]}"', classe="page-fiche"))


def page_carte(clips, variance):
    R, B = "../", "../../"
    n = len(clips)
    corps = f"""<main id="contenu" class="page-carte-main">
{fil(R, ("La carte des empreintes", None))}
<section class="carte-tete panneau tete" aria-labelledby="titre-carte">
  {titre_cinetique("La carte des empreintes", "h1", "titre-carte")}
  <p class="intro">Les {n} clips placés selon leur ressemblance. L’empreinte de chacun réunit la clarté de son image sur dix instants, son contraste,
  ses couleurs (trois dominantes en OKLab), les seize bandes de fréquence de son son, et sa durée ; une analyse en composantes principales la réduit à deux axes
  ({nombre(variance * 100, 0)} % de l’information gardée). Deux voisins se ressemblent.
  Molette ou pincement pour zoomer : de près, les points deviennent des affiches. Glisser pour voyager, clic pour ouvrir.</p>
</section>
<div class="carte-cadre">
  <canvas id="carte" tabindex="0" role="img" aria-label="Constellation des {n} clips ; la liste plus bas donne les mêmes clips au clavier"></canvas>
  <div class="carte-outils"><button type="button" class="mini" id="carte-zoom-plus" aria-label="Zoomer">+</button><button type="button" class="mini" id="carte-zoom-moins" aria-label="Dézoomer">−</button><button type="button" class="mini" id="carte-recentrer">Recentrer</button></div>
  <p class="carte-info" aria-live="polite"></p>
  <p class="carte-axe y" aria-hidden="true">↑ {carte.axes[1][0]} · ↓ {carte.axes[1][1]}</p><p class="carte-axe x" aria-hidden="true">← {carte.axes[0][0]} · {carte.axes[0][1]} →</p>
</div>
<details class="carte-liste" id="carte-liste-boite">
  <summary>La carte au clavier : les clips rangés de gauche à droite, par famille</summary>
  <div id="carte-liste"></div>
</details>
</main>"""
    ecrire(os.path.join(PAGES, "carte.html"), page("La carte des empreintes · Sélénophone", "Constellation des clips rangés par ressemblance.", R, B, corps,
                                                   ' data-page="carte"', classe="page-carte"))


def page_ecoute(sons, clips):
    R, B = "../", "../../"
    total = sum(m["duree"] for m in sons)
    nc = sum(1 for m in sons if clips[m["clip"]]["mp3"] == m["rel"])
    corps = f"""<main id="contenu" class="ecoute">
{fil(R, ("La salle d’écoute", None))}
<section class="ecoute-tete panneau tete" aria-labelledby="titre-ecoute">
  {titre_cinetique("La salle d’écoute", "h1", "titre-ecoute")}
  <p class="intro">{len(sons)} morceaux ({duree_fr(total)}) : les {nc} chansons des clips, puis les morceaux d’Emma Delune et la musique de la station.
  Chaque disque est une <strong>fleur spectrale</strong> : seize pétales dont la longueur suit les seize bandes de fréquence mesurées sur le morceau.
  L’onde est calculée sur le vrai son ; un clic dessus vous place dans le morceau. Pendant la lecture, la lumière du fond vibre sur le spectre.
  Pour écouter en naviguant : <button type="button" class="bouton" id="btn-musique-page">♫ Lecteur en fenêtre</button></p>
</section>
<section class="pistes">{"".join(piste(m, R, clips, i) for i, m in enumerate(sons))}</section>
</main>"""
    ecrire(os.path.join(PAGES, "ecoute.html"), page("La salle d’écoute · Sélénophone", f"{len(sons)} chansons et musiques avec onde et spectre réels.", R, B, corps, ' data-page="ecoute"', classe="page-ecoute"))


def page_suite(clips, total):
    R, B = "../", "../../"
    items = "".join(f'<li><button type="button" data-n="{c["k"]}" style="--c1:{c["c"][0]}"><img src="{R}{c["poster"]}" alt="" width="36" height="64" loading="lazy">'
                    f'<span>n° {c["num"]} · {E(c["nom"])}</span><small>{mmss(c["duree"])}</small></button></li>' for c in clips)
    corps = f"""<main id="contenu" class="suite">
{fil(R, ("Vidéos à la suite", None))}
<section class="suite-tete panneau tete" aria-labelledby="titre-suite">
  {titre_cinetique("Vidéos à la suite", "h1", "titre-suite")}
  <p class="intro">Les {len(clips)} clips l’un après l’autre ({duree_fr(total)}), dans l’ordre du calendrier ou au hasard. Flèches ← → : clip précédent ou suivant ;
  <kbd>Espace</kbd> : lecture ou pause.</p>
</section>
<div class="suite-scene">
  <div class="ecran suite-ecran"><video id="suite-video" controls playsinline preload="metadata" aria-label="Lecteur des clips à la suite"></video></div>
  <div class="suite-panneau panneau">
    <p class="suite-titre" id="suite-titre" aria-live="polite">—</p>
    <div class="suite-commandes">
      <button type="button" class="mini" id="suite-prec">⏮ Précédent</button>
      <button type="button" class="bouton bouton-plein" id="suite-jouer">▶ Lecture</button>
      <button type="button" class="mini" id="suite-suiv">Suivant ⏭</button>
      <button type="button" class="mini" id="suite-alea" aria-pressed="false">⤮ Au hasard</button>
      <button type="button" class="mini" id="suite-boucle" aria-pressed="true">↻ En boucle</button>
    </div>
    <ol class="suite-liste" id="suite-liste">{items}</ol>
  </div>
</div>
</main>"""
    ecrire(os.path.join(PAGES, "suite.html"), page("Vidéos à la suite · Sélénophone", f"Les {len(clips)} clips d’Emma Delune à la suite.", R, B, corps, ' data-page="suite"', classe="page-suite"))


def lecteur(sons, clips):
    R, B = "../", "../../"
    pl = [{"t": m["nom"], "s": "../" + quote(m["rel"]), "o": round(m["duree"], 2), "z": mmss(m["duree"]), "pics": [round(v, 2) for v in m["pics"][::2]],
           "g": [m["c1"], m["c2"]], "f": m["flocon"], "v": clips[m["clip"]]["c"], "sp": m["id"], "pk": m["pack"]} for m in sons]
    corps = f"""<main class="lecteur platine" aria-label="Lecteur de musique">
  <h1 class="platine-titre">♫ Platine du Sélénophone</h1>
  <div class="platine-scene" aria-hidden="true">
    <svg class="platine-onde" viewBox="-160 -160 320 320"><g id="onde-anneau"></g><circle class="platine-progres" r="152" pathLength="1000"></circle></svg>
    <div class="platine-disque"><canvas id="platine-figure" width="220" height="220" aria-hidden="true"></canvas><span class="disque-etiquette"></span></div>
  </div>
  <p id="titre-piste" class="titre-piste" aria-live="polite">—</p>
  <div class="temps"><span id="temps-ecoule">0:00</span><input id="progression" type="range" min="0" max="1000" value="0" aria-label="Position dans le morceau"><span id="temps-total">0:00</span></div>
  <div class="commandes">
    <button type="button" id="btn-alea" aria-pressed="false" aria-label="Aléatoire">⤮</button>
    <button type="button" id="btn-prec" aria-label="Précédent">⏮&#xFE0E;</button>
    <button type="button" id="btn-lecture" class="btn-lecture" aria-label="Lecture">▶</button>
    <button type="button" id="btn-suiv" aria-label="Suivant">⏭&#xFE0E;</button>
    <button type="button" id="btn-repet" aria-pressed="false" aria-label="Répéter la liste">↻</button>
  </div>
  <label class="volume">Volume <input id="volume" type="range" min="0" max="1" step="0.01" value="1"><span id="volume-val">100 %</span></label>
  <p id="vide" class="vide" hidden>Aucune musique dans ce dossier.</p>
  <ol id="liste" class="liste-pistes"></ol>
  <audio id="audio" preload="metadata"></audio>
</main>
<script>window.PLAYLIST = {json.dumps(pl, ensure_ascii=False)};</script>
<script src="lecteur.js" defer></script>
<script src="platine.js" defer></script>"""
    ecrire(os.path.join(SITE, "musique.html"), page("♫ Platine du Sélénophone", "Lecteur de musique en fenêtre.", R, B, corps, lecteur=True, classe="page-lecteur"))


# ------------------------------------------------------------------------------------------------ données JS
POLICES = [["Didone", "Didot,'Bodoni MT','Bodoni 72',Georgia,serif"], ["Georgia", "Georgia,'Times New Roman',serif"],
           ["Segoe UI", "'Segoe UI',system-ui,sans-serif"], ["Cambria", "Cambria,Georgia,serif"],
           ["Palatino", "'Palatino Linotype','Book Antiqua',Palatino,serif"], ["Trebuchet", "'Trebuchet MS',sans-serif"],
           ["Calligraphie", "'Segoe Script','Brush Script MT',cursive"], ["Verdana", "Verdana,Geneva,sans-serif"], ["Consolas", "Consolas,'Courier New',monospace"]]


def donnees(clips, sons, grs, pals, ambs, titre):
    l = {k: {"n": v["n"], "g": v["g"], "p": 1, "j": v["a"]["jour"], "s": v["a"]["nuit"]} for k, v in pals.items()}
    l.update({g["id"]: {"n": nom_graine(g), "g": [g["vif"], g["autre"]], "i": g["k"], "j": ambs[g["id"]]["jour"], "s": ambs[g["id"]]["nuit"]} for g in grs})
    amb = {"defaut": PALETTE, "ordre": list(pals) + [g["id"] for g in grs], "l": l, "familles": {p[0]: ids[0] for p, ids in zip(PHASES, strates_graines.res) if ids}}
    js = f"""/* Généré par generer.py — les 10 palettes du prompt (défaut : {PALETTE}) + {len(grs)} graines tirées des couleurs des clips, × jour/nuit (contraste vérifié), et polices.
   SYNCHRONE : anti-flash. */
window.AMBIANCES = {json.dumps(amb, ensure_ascii=False, separators=(",", ":"))};
window.POLICES = {json.dumps(POLICES, ensure_ascii=False)};
(function () {{
  "use strict";
  var H = document.documentElement, A = window.AMBIANCES;
  function lire(k) {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }}
  var NOMS = ["--fond", "--fond-carte", "--texte", "--accent1", "--accent2", "--bordure"];
  var auto = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
  /* Applique une ambiance : 6 couleurs de thème + 2 couleurs de la graine (moteur de lumière, titres) sur <html>. */
  window.appliquerAmbiance = function (slug, mode) {{
    if (!A.l[slug]) slug = A.defaut;
    var a = A.l[slug], choisi = mode === "jour" || mode === "nuit" || mode === "auto" ? mode : "auto";
    var reel = choisi === "auto" ? (auto && auto.matches ? "nuit" : "jour") : choisi;
    var v = reel === "jour" ? a.j : a.s, g = a.g;
    for (var i = 0; i < 6; i++) H.style.setProperty(NOMS[i], v[i]);
    H.style.setProperty("--g1", g[0]); H.style.setProperty("--g2", g[1]); H.style.setProperty("--g3", v[3]);
    H.style.setProperty("--ambiance", "linear-gradient(135deg," + g[0] + "," + g[1] + ")");
    H.setAttribute("data-ambiance", slug); H.setAttribute("data-mode", reel); H.setAttribute("data-mode-choisi", choisi);
  }};
  window.ambianceVoulue = function () {{
    var mode = lire("mode");
    if (mode !== "jour" && mode !== "nuit" && mode !== "auto") mode = "nuit"; // la face cachée : la nuit par défaut
    var slug = lire("ambiance") || A.defaut, fam = H.getAttribute("data-famille");
    if (fam && A.familles[fam] && lire("cameleon") === "1") slug = A.familles[fam];
    return [slug, mode];
  }};
  var v = window.ambianceVoulue();
  window.appliquerAmbiance(v[0], v[1]);
  if (auto && auto.addEventListener) auto.addEventListener("change", function () {{ var w = [H.getAttribute("data-ambiance"), H.getAttribute("data-mode-choisi")]; if (w[1] === "auto") {{ window.appliquerAmbiance(w[0], w[1]); document.dispatchEvent(new CustomEvent("ambiance")); }} }});
  var p = lire("police"), P = window.POLICES, k = 0;
  for (var j = 0; j < P.length; j++) if (P[j][0] === p) k = j;
  H.style.setProperty("--police", P[k][1]);
}})();
"""
    ecrire(os.path.join(SITE, "ambiances.js"), js)
    son_de = {m["rel"]: k for k, m in enumerate(sons)}
    I = [[0, f"clip-{c['num']:02d}.jpg", c["famille"], c["c"][0][1:], c["c"][1][1:], c["c"][2][1:], c["x"], c["y"], c["cousins"], c["strate"],
          round(c["Lsd"] * 100), round(c["L"] * 100), round(c["C"] * 1000), round(c["duree"], 1), son_de.get(c["mp3"], -1), c["voix"], c["nom"],
          c["paroles"], c["scene"], c["rel"], c["pack"], c["w"], c["h"]] for c in clips]
    info = {"id": ID, "titre": titre, "icones": len(clips), "musiques": len(sons), "duree": round(sum(c["duree"] for c in clips))}
    musiques = [{"id": m["id"], "nom": m["nom"], "d": round(m["duree"], 2), "g": [m["c1"], m["c2"]], "f": m["flocon"], "v": m["clip"], "pk": m["pack"], "rel": m["rel"]} for m in sons]
    js2 = f"""/* Généré par generer.py — données du site (aucun fetch : lisible en file://).
   ICONES[k] = [dossier, affiche, famille, c1, c2, c3, x 0–1000, y 0–1000, cousins, phase, contraste %, clarté %, chroma ‰,
                durée s, chanson (indice MUSIQUES), id du son de l'image, titre, paroles, scène, vidéo, paquet du spectre de l'image, largeur, hauteur] */
window.ICONES = {json.dumps(I, ensure_ascii=False, separators=(",", ":"))};
window.DOSSIERS = ["_site/miniatures"];
window.FAMILLES = {json.dumps([[f[0], f[1]] for f in FAMILLES], ensure_ascii=False)};
window.STRATES = {json.dumps([[p[0], p[1], "index.html#phase-" + str(k + 1)] for k, p in enumerate(PHASES)], ensure_ascii=False)};
window.GALERIES = [];
window.REMARQUABLES = {json.dumps([c["k"] for c in clips])};
window.MUSIQUES = {json.dumps(musiques, ensure_ascii=False, separators=(",", ":"))};
window.NOMS_COULEURS = {json.dumps([[n, h[1:]] for n, h in NOMS_COULEURS], ensure_ascii=False, separators=(",", ":"))};
window.MODULES = {json.dumps(MODULES)};
window.SITE_INFO = {json.dumps(info, ensure_ascii=False)};
"""
    ecrire(os.path.join(SITE, "donnees.js"), js2)
    return len(js2.encode("utf-8"))


# ------------------------------------------------------------------------------------------------ contrôle du contraste
def controle(ambs):
    echecs, lignes = [], []
    seuils = {"texte": 7.0, "accent1": 4.5, "accent2": 3.0, "bordure": 3.0, "fond/accent1": 4.5}
    for gid, a in ambs.items():
        for mode in ("jour", "nuit"):
            m = a[mode + "_min"]
            for k, s in seuils.items():
                if m[k] < s:
                    echecs.append(f"{gid}/{mode} {k} {m[k]:.2f} < {s}")
            lignes.append((gid, mode, m))
    voile = hexa(mix((255, 255, 255), hx(NUIT), 0.78))   # nuit à 78 % posée sur le blanc le plus fort
    fixes = [("Accueil pastels / encre #1f1020", ["#fbc2eb", "#a6c1ee", "#d4fc79", "#ffecd2", "#89f7fe", "#e0c3fc", "#ffd56b"], "#1f1020", 4.5),
             ("Musique miel / brun #2a1410", ["#f6c3cf", "#f3d9a0", "#f0cd72"], "#2a1410", 4.5),
             (f"Toast, allumage, télémétrie : régolithe {CREME} sur nuit {NUIT}", [NUIT], CREME, 4.5),
             (f"Curseur : étiquette {NUIT} sur régolithe {CREME}", [CREME], NUIT, 4.5),
             (f"Curseur : centre cuivre {CUIVRE} cerné de nuit {NUIT} (élément d'interface)", [NUIT], CUIVRE, 3.0),
             (f"Numéro des lunes {CREME} sur pastille nuit 85 % au-dessus du blanc", [hexa(mix((255, 255, 255), hx(NUIT), 0.85))], CREME, 4.5),
             (f"Légende du spectacle {CREME} sur voile nuit 78 % au-dessus du blanc", [voile], CREME, 4.5),
             (f"Carte : info {CREME} sur nuit 90 % au-dessus du blanc", [hexa(mix((255, 255, 255), hx(NUIT), 0.9))], CREME, 4.5)]
    for nom, fonds, txt, s in fixes:
        r = min(ratio(hx(txt), hx(f)) for f in fonds)
        lignes.append((nom, "fixe", {"ratio": r}))
        if r < s:
            echecs.append(f"{nom} {r:.2f} < {s}")
    for k in seuils:
        p = min((l for l in lignes if l[1] != "fixe"), key=lambda l: l[2][k])
        print(f"  {k:<13} pire {p[2][k]:5.2f}:1  ({p[0]} / {p[1]})")
    for l in lignes:
        if l[1] == "fixe":
            print(f"  {l[0]:<72} {l[2]['ratio']:5.2f}:1")
    return echecs


# ------------------------------------------------------------------------------------------------ inscription
CURSEUR = {
    "forme": "croissant de lune de 30 px dont la phase se remplit avec le niveau du son sous le pointeur, incliné selon la vitesse",
    "centre": "point cuivre #e0965a de 5 px cerclé de nuit #0c0c0e puis de régolithe #f3efe8, exactement sur le point visé",
    "couleur": "cuivre lunaire ; sur une affiche, la couleur dominante du clip survolé",
    "trainee": "poussière de régolithe qui retombe en gravité lunaire (1/6 g) sous le pointeur (canvas, 160 grains max)",
    "survol": "un satellite en orbite + 4 coins de visée qui se referment sur la carte + télémétrie « ☾ Regarder · titre · durée · niveau »",
    "clic": "alunissage : anneau de cratère dans le shader + 8 à 14 éclats de régolithe en paraboles lunaires",
}


def inscrire(clips, sons, titre):
    man = {"id": ID, "titre": titre, "date": AUJOURDHUI, "palette": PALETTE, "medias": len(clips) + len(sons),
           "types": ["vidéos", "clips", "audio", "musique", "images"], "apercu": "_site/apercu.jpg", "curseur": CURSEUR}
    ecrire(os.path.join(SITE, "site.json"), json.dumps(man, ensure_ascii=False, indent=1))
    reg = os.path.join(BIBLIO, "curseurs.json")
    if os.path.isfile(reg):
        r = json.load(open(reg, encoding="utf-8"))
        champs = ("forme", "centre", "couleur", "trainee", "survol", "clic")
        mini = len(champs)
        for c in r["curseurs"]:
            if c["site"] != ID:
                diff = [k for k in champs if c.get(k) != CURSEUR[k]]
                assert len(diff) >= 3, f"curseur trop proche de {c['site']}"
                mini = min(mini, len(diff))
        r["curseurs"] = [c for c in r["curseurs"] if c["site"] != ID] + [dict(site=ID, date=AUJOURDHUI, univers="Sélénophone : station d'écoute lunaire (2076) sur la face cachée, les 88 clips d'Emma Delune en lunaison de 8 phases, régolithe et cuivre", reference="_site/univers.md du site", **CURSEUR)]
        ecrire(reg, json.dumps(r, ensure_ascii=False, indent=2))
        print(f"Curseur inscrit dans curseurs.json ({len(r['curseurs'])} curseurs, au moins {mini} champs sur 6 différents de chaque autre).")


def apercu():
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome):
        return print("Chrome introuvable : apercu.jpg non produit")
    png = os.path.join(SITE, "apercu.png")
    url = "file:///" + os.path.join(RACINE, "index.html").replace("\\", "/")
    subprocess.run([chrome, "--headless=new", "--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--hide-scrollbars", "--window-size=1280,800",
                    "--virtual-time-budget=8000", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-prefers-reduced-motion", f"--screenshot={png}", url],
                   capture_output=True, timeout=120)  # mouvement réduit : état final, sans entrée animée
    if os.path.exists(png):
        from PIL import Image
        im = Image.open(png).convert("RGB")
        im.thumbnail((640, 640))
        im.save(os.path.join(SITE, "apercu.jpg"), quality=86)
        os.remove(png)
        print("Aperçu : _site/apercu.jpg")



# ------------------------------------------------------------------------------------------------ principal
def main():
    clips = lire_clips()
    sons = lire_sons(clips)
    total = sum(c["duree"] for c in clips)
    titre = f"Sélénophone — les {len(clips)} clips d’Emma Delune"
    variance = carte(clips)
    # thèmes
    grs = graines(clips)
    T = np.array([hx(col) for c in clips for col in c["c"]] + [hx(m[k]) for m in sons for k in ("c1", "c2")], dtype=float)
    T = np.unique(T, axis=0)
    ambs = {g["id"]: ambiance(hx(g["vif"]), hx(g["autre"]), T) for g in grs}
    pals = palettes(T)
    strates_graines.res = strates_graines(clips, grs) if grs else [[] for _ in PHASES]
    nb_paquets, poids_sp = paquets(sons + clips)
    print(f"Profil : {len(clips)} clips ({duree_fr(total)}), {sum(1 for c in clips if c['h'] > c['w'])} verticaux ; "
          f"{len(sons)} chansons et musiques ({duree_fr(sum(m['duree'] for m in sons))})")
    print("Familles : " + ", ".join(f"{f[1]} {sum(1 for c in clips if c['famille'] == k)}" for k, f in enumerate(FAMILLES)))
    print(f"Carte : {len(clips)} points, variance expliquée {variance * 100:.1f} % ; axes {carte.axes}")
    print(f"Spectres : {nb_paquets} paquets, {poids_sp / 1e6:.1f} Mo")
    print(f"donnees.js : {donnees(clips, sons, grs, pals, ambs, titre) / 1e3:.0f} ko")
    page_accueil(clips, sons, titre, total)
    for c in clips:
        page_fiche(c, clips, sons)
    page_carte(clips, variance)
    page_ecoute(sons, clips)
    page_suite(clips, total)
    lecteur(sons, clips)
    print(f"Pages : index.html · pages/ ({len(clips)} fiches + carte + écoute + suite) · _site/musique.html ({len(sons)} pistes)")
    print("Modules : " + ", ".join(k for k, v in MODULES.items() if v))
    print("Écartés : " + ", ".join(k for k, v in MODULES.items() if not v))
    print(f"Palette choisie : {PALETTE} ; thèmes : 10 palettes + {len(grs)} graines × jour/nuit")
    for g in grs:
        print(f"  graine {nom_graine(g):<34} {g['vif']} {g['autre']}")
    for k, v in pals.items():
        print(f"  {v['n']:<26} nuit {' '.join(v['a']['nuit'])}")
    print(f"Contraste (pire cas lumière {AURORE:.0%} / verre {VERRE:.0%} sur les {len(T)} couleurs distinctes de la collection) :")
    echecs = controle({**ambs, **{k: v["a"] for k, v in pals.items()}})
    if echecs:
        print("ÉCHECS :\n  " + "\n  ".join(echecs))
        sys.exit(1)
    print("Contraste : 0 échec")
    if "--sans-inscription" not in sys.argv:
        inscrire(clips, sons, titre)
        apercu()
        a = os.path.join(BIBLIO, "actualiser_sites.py")
        if os.path.isfile(a):
            subprocess.run([sys.executable, a])


if __name__ == "__main__":
    main()
