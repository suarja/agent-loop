---
name: running-the-conversation-loop
description: Garder les retours humains et leur donner une place durable dans le projet.
---

# La boucle de conversation

À chaque correction de l'utilisateur, garder ses mots et la sortie complète avec `boucle note`. Distinguer une correction de sortie (`--corrige sortie`) d'une correction de méthode (`--corrige facon`).

Choisir la portée : cet agent ou le kit partagé. Nommer la famille d'erreur, puis ranger dans un contrôle, une règle, un skill ou un juge avec `boucle range`.

Lire les corrections sans place avec `boucle a-ranger`. Vérifier l'effet au tour suivant et compter les familles avec `boucle compte`. Continuer le travail autorisé ; une correction ne constitue pas un ordre d'arrêt.

Pour garder un cas, utiliser `boucle cas` avec l'entrée, la sortie réelle et les informations d'exécution. Ne jamais inventer un résultat ou remplacer le média par une description. Les journaux restent dans le projet courant.
