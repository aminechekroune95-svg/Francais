# Révisions

Site personnel de révision, protégé par un mot de passe. Les textes et les audios de cette version sont chiffrés.

Pour modifier le site : `BACFR_MDP='…' python3 coffre.py ../prive`, puis, depuis `../prive`, `python3 outils/build_site.py` et `python3 outils/publier.py <ce dossier>`.

Nouvelle fiche ou fiche modifiée : `python3 outils/audio_oeuvre.py <œuvre> <fiche>` (audio et instants des mots), puis `python3 outils/paroles.py <œuvre>` (texte suivi). Lectures linéaires : `python3 outils/paroles_ll.py`.

État au 26 décembre 2026 : flashcards complètes, texte suivi pour toutes les pistes, plan de révision, citations, atelier, répétition espacée. Ne jamais ajouter de fiche ou de carte en clair dans ce dépôt : tout passe par les commandes ci-dessus.
