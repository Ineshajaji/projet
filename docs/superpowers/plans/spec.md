# Spec

Le projet regroupe la vision, les gestes et la voix pour piloter la tortue.
Chaque source envoie une commande, et un arbitre choisit celle qui pilote la
tortue a chaque instant. Le code de communication (noeuds ROS2, affichage) est
deja fourni. Il reste six fonctions de decision a ecrire :

- choisir_meilleure dans code/object_tracker.py
- construire_schema dans code/regleur.py
- LisseurCible.mettre_a_jour dans code/navigator.py
- calculer_consigne dans code/navigator.py
- reconnaitre dans code/gesture_commands.py
- Arbitre.arbitrer dans code/arbiter.py

Pour chaque fonction, suivre son docstring et son commentaire Indice.
La suite test/ doit passer en entier.
Ne fais que ce que le plan en cours demande.

Interdit : modifier les fichiers de test/, changer la signature d'une fonction
existante, ajouter une dependance, modifier le code de Lab1/ ou de Devoir1/.
