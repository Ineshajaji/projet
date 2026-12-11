# Plan 1 : choisir_meilleure



Dans code/object_tracker.py, remplacer le raise NotImplementedError de choisir_meilleure.

Ne pas modifier test/.



YOLO peut detecter plusieurs objets dans la meme image. On garde celui dont on
est le plus sur.



* si la liste detections est vide : rendre None
* sinon : rendre la detection qui a la plus grande confiance (champ confiance)
* ne jamais rendre simplement la derniere detection de la liste



Tests : test_choisir_meilleure_retient_la_plus_confiante_pas_la_derniere,

test_choisir_meilleure_sur_liste_vide_rend_none


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.
