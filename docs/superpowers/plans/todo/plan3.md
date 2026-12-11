# Plan 3 : LisseurCible.mettre_a_jour



Dans code/navigator.py, remplacer le raise NotImplementedError de la methode
mettre_a_jour de la classe LisseurCible.

Ne pas modifier test/.



YOLO redetecte l'objet a chaque image et son centre bouge un peu. On lisse la
position pour que la tortue ne tremble pas.

On note a = self._alpha et (x, y) = mesure.



* si self._valeur est None : c'est la premiere mesure, on la garde telle quelle
* sinon : nouvelle valeur = ancienne + a * (mesure - ancienne), pour x et pour y

Ranger le resultat dans self._valeur.



Rendre self._valeur.



Tests : test_premiere_mesure_est_adoptee_telle_quelle_sans_lissage,

test_deuxieme_mesure_se_deplace_de_exactement_alpha_vers_la_nouvelle_valeur,

test_reset_oublie_la_cible


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.
