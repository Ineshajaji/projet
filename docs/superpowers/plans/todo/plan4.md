# Plan 4 : calculer_consigne



Dans code/navigator.py, remplacer le raise NotImplementedError de calculer_consigne.

Ne pas modifier test/.



La tortue doit aller vers la cible. Si elle ne regarde pas vers la cible, elle
tourne d'abord sur place, sinon elle ferait une spirale.

On note d = distance((pose.x, pose.y), cible),
e = heading_error(pose.theta, (pose.x, pose.y), cible),
k = settings["angular_gain"], tol = settings["heading_tolerance_rad"].



* si d < settings["goal_tolerance"] : phase "arrivee", Twist(0.0, 0.0), arrivee=True
* si abs(e) > tol : phase "orientation", vitesse lineaire 0, vitesse angulaire k*e
* sinon : phase "approche", vitesse lineaire settings["linear_speed"], vitesse angulaire k*e

Passer chaque vitesse dans _saturer avec settings["vitesse_lineaire_max"]
et settings["vitesse_angulaire_max"].



Rendre Consigne(twist=..., erreur_cap_rad=e, distance_restante=d, arrivee=..., phase=...).



Tests : test_cible_droit_devant_et_loin_donne_la_phase_approche,

test_cible_derriere_la_tortue_impose_une_rotation_avant_toute_avance,

test_erreur_de_cap_extreme_ne_depasse_jamais_vitesse_angulaire_max


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.

Attention : Twist prend 2 nombres seulement, Twist(lineaire, angulaire). Jamais Twist(a, b, c).
Ne pas ecrire de vitesse a la main : la prendre dans la configuration.
