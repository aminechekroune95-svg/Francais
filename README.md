# Bac de français — révisions

Site (et app installable) de révision du bac de français : **https://aminechekroune95-svg.github.io/Francais/**

## Ce qu'il y a dedans

```
Écrit  (dissertation)
└─ Poésie · Rimbaud, Cahier de Douai — parcours « Émancipations créatrices »
   └─ 35 fiches (13 transversales + 22 poèmes), chacune avec son audio (2 h 26)
      dont les lettres de Rimbaud (amorces) et les préfaces / regards critiques
Oral  (lectures linéaires)
└─ Ma Bohème · Au Cabaret-Vert · Le Dormeur du val · Une charogne (v. 25-48)
   ├─ le texte annoté pour la diction (e muets, diérèses, liaisons, enjambements, rejets)
   ├─ l'explication, découpée en chapitres (intro, lecture, problématique, mouvements, conclusion)
   └─ l'audio complet : explication + lecture du poème, vers par vers
└─ 2ᵉ partie : présenter le Cahier de Douai (présentation modèle + 10 questions d'entretien)
Ma liste de révision : cases à cocher, gardées sur le téléphone
```

- **Lecteur** : vitesse réglable, reprise là où tu t'es arrêté, commandes sur l'écran de verrouillage.
  Dans une lecture linéaire, les boutons ⏮ ⏭ sautent d'un chapitre à l'autre ; toucher un vers le fait entendre seul.
- **Hors-ligne** : bouton « Hors-ligne » → télécharge l'écrit, l'oral, ou tout. Ensuite tout marche sans réseau.
- **Installable** : Safari → Partager → « Sur l'écran d'accueil » (iPhone) ; menu → « Installer l'application » (Android).

## Fichiers

| Dossier | Contenu |
|---|---|
| `fiches/ecrit/douai/` | les 33 fiches en Markdown (pour NotebookLM) |
| `fiches/oral/` | les lectures linéaires en Markdown (texte annoté + explication) et la 2ᵉ partie de l'oral |
| `data/` | ce que lit le site (`catalogue.json`, une fiche JSON par œuvre et par texte, `liste.json`) |
| `audio/ecrit/douai/`, `audio/oral/` | les MP3 |
| `sources/oral/` | les scripts d'oral d'origine |
| `outils/` | gabarit du site, service worker, générateur (`build_site.py`), chaîne audio des LL (`ll/`) |

## Ajouter une œuvre ou un texte

1. Écrit : une nouvelle fiche du Cahier de Douai = un Markdown dans `fiches/ecrit/douai/` + son MP3 `NN-<même nom>.mp3`
   dans `audio/ecrit/douai/` (elle est intégrée toute seule). Une nouvelle œuvre : un fichier `data/ecrit/<oeuvre>.json`
   et l'œuvre passée en `statut: "ok"` dans `outils/build_site.py`.
2. Oral : ajouter le script dans `sources/oral/`, la partition annotée du texte dans `outils/ll/poemes.py`,
   lancer `outils/ll/build_ll.py` (voix Microsoft « Rémy », vérification phonétique de chaque vers), puis l'ajouter à `ORDRE`.
3. `python3 outils/build_site.py` régénère `data/catalogue.json`, `index.html` et `sw.js`.
