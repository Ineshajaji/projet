# Plan 2 : construire_schema



Dans code/regleur.py, remplacer le raise NotImplementedError de construire_schema.

Garder les lignes deja ecrites au debut (noms et le test de liste vide).
Ne pas modifier test/.



Le schema dit au LLM quelle forme doit avoir sa reponse. Le LLM ne peut regler
que les parametres de la configuration.



Le schema est un dict JSON de type "object" avec une propriete "reglages" :

* "reglages" est une liste ("array")
* chaque element est un "object" avec "parametre", "valeur" et "justification"
* "parametre" est un texte dont "enum" vient de la variable noms
* "valeur" est un nombre, "justification" est un texte

Ne jamais ecrire les noms des parametres a la main dans "enum".



Rendre le schema.



Tests : test_construire_schema_enumere_les_noms_declares,

test_construire_schema_suit_une_configuration_differente_pas_une_liste_figee


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.
