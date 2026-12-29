# « GRATUIT » : le film d'exemple

31 secondes, 743 images, 24 images par seconde. Tout est généré par code, sans modèle 3D téléchargé.

| Fichier | Rôle |
|---|---|
| `common.py` | Outils : scène, matières, formes, caméra, lumières |
| `s1.py` | « C'est gratuit ? » s'écrit, plongée dans le curseur |
| `s2.py` | Couloir de serveurs, puis ventilateur |
| `s4.py` | Mine à ciel ouvert, puis métal en fusion |
| `s6.py` | La ville posée sur une puce |
| `s7.py` | « Oui. » |
| `s8.py` | Le titre barré par le métal |
| `run.py` | Lance un rendu. Il reprend là où il s'est arrêté |
| `looks.py`, `grade.py`, `final.py` | Étalonnage et images finales |
| `son.py` | Musique et bruitages, créés par code |

Il n'y a pas de `s3` ni de `s5` : ces plans ont été réunis avec leurs voisins.

## Installation

Testé avec Python 3.13 et Blender 5.3.1 sous Linux.

```bash
pip install bpy==5.3.1 numpy scipy pillow OpenEXR
```

Il faut aussi `ffmpeg`.

## Essayer une seule image

```bash
python3 run.py s6 still 505 50
```

`505` est le numéro de l'image, `50` la taille en pourcentage. Le résultat est un fichier EXR dans `stills/`.

## Refaire tout le film

```bash
for s in s1 s2 s4 s6 s7 s8; do python3 run.py $s anim; done
python3 final.py
python3 son.py
ffmpeg -framerate 24 -i png/%04d.jpg -i son.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest GRATUIT.mp4
```

Sans carte graphique, sur 2 cœurs, le rendu a pris environ 2 h 30.

## Polices

Le film utilise Inter et Poppins, à installer à part. Indique leur emplacement avec `POLICE_TEXTE` et `POLICE_TITRE`. Sans elles, Blender prend sa police par défaut.
