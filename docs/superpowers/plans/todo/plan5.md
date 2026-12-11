# Plan 5 : reconnaitre



Dans code/gesture_commands.py, remplacer le raise NotImplementedError de reconnaitre.

Garder les lignes deja ecrites au debut (si aucune main, rendre None).
Ne pas modifier test/.



L'ordre des tests est une regle de securite : l'arret d'urgence est cherche en
premier, sur toutes les mains.

Pour chaque main : points = to_pixels(main, image_width, image_height),
puis count_folded_fingers(points, hand_metrics(points)).



* paume ouverte sur une des mains (doigts replies == projet_cfg["gesture_open_hand_fingers"]) :
  Geste "paume_ouverte", Twist(0.0, 0.0), urgence=True
* sinon, au moins projet_cfg["gesture_go_hands"] mains : Geste d'avance,
  vitesse lineaire projet_cfg["linear_speed"] bornee par projet_cfg["vitesse_lineaire_max"]
* sinon, une main avec le pouce leve (analyse_hand(main, image_width, image_height, devoir1_cfg).is_up) :
  angle = inclinaison_main(main, image_width, image_height, devoir1_cfg["min_vector_norm"])
  si abs(angle) < ZONE_MORTE_DEG : Geste "pouce_leve_neutre", vitesse angulaire 0
  sinon : Geste "pouce_leve_rotation", vitesse angulaire projet_cfg["angular_gain"] * angle en radians,
  bornee par projet_cfg["vitesse_angulaire_max"]
* sinon : rendre None



Rendre le Geste.



Tests : test_paume_ouverte_declenche_larret_durgence,

test_paume_ouverte_en_deuxieme_main_declenche_quand_meme_larret,

test_deux_mains_ni_ouvertes_donnent_lavance,

test_inclinaison_forte_donne_une_rotation_non_nulle_et_saturee


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.

Attention : Twist prend 2 nombres seulement, Twist(lineaire, angulaire). Jamais Twist(a, b, c).
Ne pas ecrire de vitesse a la main : la prendre dans la configuration.
