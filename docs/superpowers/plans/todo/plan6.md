# Plan 6 : Arbitre.arbitrer



Dans code/arbiter.py, remplacer le raise NotImplementedError de la methode
arbitrer de la classe Arbitre.

Ne pas modifier test/.



Plusieurs modalites (geste, voix, objet) envoient des commandes. L'arbitre choisit
celle qui pilote la tortue a cet instant.

Pour chaque commande de self._commandes : age = max(0.0, instant - commande.instant).
Un age negatif veut dire une commande du futur proche : elle n'est pas perimee.



* si age > self._peremption_de(commande) : la commande est perimee, on l'ecarte
* parmi les commandes restantes : garder celle de plus grande self._priorite_de(commande)
* en cas d'egalite de priorite : garder la plus recente (plus grand commande.instant)
* s'il ne reste aucune commande : Arbitrage(Twist(0.0, 0.0), "aucune", ...), la tortue s'arrete

Ne pas supprimer de commande de self._commandes.



Rendre Arbitrage(twist=..., modalite=..., motif=commande.motif,
candidates=noms des commandes valides, perimees=noms des commandes perimees).



Tests : test_priorite_plus_haute_gagne_entre_deux_commandes_fraiches,

test_urgence_bat_une_commande_normale_plus_fraiche_et_plus_prioritaire,

test_commande_perimee_est_ecartee_et_la_tortue_sarrete,

test_commande_du_futur_proche_reste_valide_et_nest_pas_supprimee


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.

Attention : Twist prend 2 nombres seulement, Twist(lineaire, angulaire). Jamais Twist(a, b, c).
Ne pas ecrire de vitesse a la main : la prendre dans la configuration.
