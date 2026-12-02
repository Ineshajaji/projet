## plan6.md
Le plan a été révisé et aucun problème n'a été trouvé.

## Audit (lot 1 sur 2)

1. **Valeur codée en dur (R0)** - `code/gesture_commands.py`, ligne 48.
   - **Problème** : La constante `ZONE_MORTE_DEG = 12.0` est définie dans le code.
   - **Impact** : La zone morte autour de la verticale pour la rotation de la main ne peut pas être ajustée via la configuration (`ihr_config.json`). Si le tremblement de la caméra ou de la main nécessite un seuil différent, il faut modifier le code source, ce qui viole la règle R0 (aucune valeur numérique codée en dur pour les seuils).

2. **Chemin codé en dur / Couplage fort (R1, R14)** - `code/chemin_sans_nav2.py`, ligne 53.
   - **Problème** : L'ajout de `sys.path` pointe explicitement vers `Lab1/code` (`Path(__file__).resolve().parent.parent.parent / "Lab1" / "code"`).
   - **Impact** : Ce module suppose une structure de répertoire spécifique du projet académique. Si le module est déplacé ou si la structure change, l'import échouera silencieusement ou explicitement selon l'environnement. De plus, cela crée une dépendance directe vers un autre "devoir" qui devrait idéalement être gérée par un package ou une configuration de chemin plus robuste (R1 : pas de chemin codé en dur).

3. **Dépendance non déclarée potentielle / Import paresseux risqué** - `code/regleur.py`, ligne 155.
   - **Problème** : L'import de `ollama` est fait dans le constructeur (`__init__`) si le client n'est pas injecté.
   - **Impact** : Bien que ce soit un import paresseux, si la bibliothèque `ollama` n'est pas installée et qu'on tente de créer un `Regleur` sans injecter un client factice (comme dans les tests), l'erreur `ModuleNotFoundError` ne sera levée qu'à l'instantiation, et non à l'import du module. Cela complique le diagnostic si l'utilisateur oublie d'installer la dépendance. Selon les conventions, les dépendances doivent être dans `requirements.txt` (ce qui est probablement le cas), mais le risque d'erreur tardive reste un point de vigilance pour l'expérience utilisateur.

4. **Fonction `main` non testée / Chemin d'erreur non couvert** - `code/object_node.py`, `code/gesture_node.py`, `code/arbiter_node.py`.
   - **Problème** : Les fonctions `main()` gèrent `KeyboardInterrupt` et ferment les ressources, mais ce chemin spécifique (interruption utilisateur) est difficile à tester de manière unitaire sans mocks complexes de `rclpy`.
   - **Impact** : Si une exception survient pendant `node.close()` ou `rclpy.shutdown()`, le code de sortie pourrait ne pas être propre ou des ressources pourraient rester ouvertes. Les tests actuels (`test_noeuds_projet.py`) semblent se concentrer sur la logique de décision et la publication, moins sur le cycle de vie complet du processus.

5. **Silent Fallback potentiel dans `_scalaire` et `_coordonnees`** - `code/object_tracker.py`, lignes 132-150.
   - **Problème** : Les fonctions `_scalaire` et `_coordonnees` tentent plusieurs méthodes d'extraction de valeur (`.item()`, indexation, conversion float). Si aucune ne réussit ou si la valeur est inattendue, certaines branches peuvent échouer silencieusement ou lever une erreur difficile à interpréter (ex: `TypeError` sur `float(valeur)` si `valeur` est un objet complexe inattendu).
   - **Impact** : En production, si YOLO change son format de retour ou si un plugin modifie les résultats, le crash sera moins explicite qu'une vérification stricte du type attendu. R8 (pas de fallback silencieux) suggère d'être plus strict sur les types attendus.

6. **Gestion des erreurs dans `FilVocal.run`** - `code/projet_turtle.py`, ligne 128.
   - **Problème** : La méthode `run` du fil vocal capture toutes les exceptions (`except Exception as exc`) et les stocke dans `self.erreur`.
   - **Impact** : Cela empêche le fil de s'arrêter brutalement, ce qui est bien, mais cela signifie que les erreurs de logique (ex: `KeyError` dans la config, `TypeError` dans l'appel à l'LLM) seront masquées dans la variable `erreur` et ne seront visibles que si l'utilisateur lit le résumé JSON ou l'affichage. Il n'y a pas de log critique immédiat (ex: `logging.error`) qui alerte l'opérateur en temps réel que la modalité vocale est morte.

7. **Absence de validation de la configuration `topics`** - `code/arbiter_node.py`, `code/object_node.py`.
   - **Problème** : Les noeuds accèdent à `self._topics["target_topic"]`, `self._topics["gesture_topic"]`, etc., sans vérifier que ces clés existent.
   - **Impact** : Si la configuration `ihr_config.json` est incomplète (clé manquante), une `KeyError` sera levée à l'instantiation du noeud. Bien que ce soit un échec explicite, l'erreur ne nomme pas nécessairement la section de configuration manquante de manière claire pour l'utilisateur final (R3 : erreur explicite nommant la clé et le fichier).

8. **`chemin_sans_nav2.py` : `sleep` injecté mais pas vérifié** - `code/chemin_sans_nav2.py`, ligne 125.
   - **Problème** : La fonction `aller_a_pose` appelle `sleep(periode)` pour respecter la période de contrôle.
   - **Impact** : Si `sleep` est injecté comme une fonction nulle dans les tests (pour accélérer), la logique de contrôle est validée, mais en production, si `time.sleep` est bloqué ou si le système est surchargé, la précision du contrôle (gains PID, etc.) peut se dégrader sans avertissement. C'est un risque de performance plutôt que de bug logique, mais il mérite d'être noté.

9. **`gesture_commands.py` : `ZONE_MORTE_DEG` utilisé sans configuration** - `code/gesture_commands.py`, ligne 125.
   - **Problème** : La constante `ZONE_MORTE_DEG` est utilisée directement dans `reconnaitre`.
   - **Impact** : Comme noté au point 1, cela empêche l'ajustement fin du comportement de la main sans recompiler/éditer le code.

10. **`arbiter_node.py` : `nom_action_depuis_twist` dépend de la config `actions`** - `code/arbiter_node.py`, ligne 85.
    - **Problème** : La fonction lève une `KeyError` si les actions de base ne sont pas dans la config.
    - **Impact** : C'est un bon comportement (R3), mais l'erreur ne précise pas que c'est la section `devoir2.actions` qui est en cause, ce qui peut être confus si l'utilisateur a une config partiellement remplie.

## Audit (lot 2 sur 2)

1. **Valeur codée en dur (R0)** - `code/gesture_commands.py`, ligne 48.
   - **Problème** : La constante `ZONE_MORTE_DEG = 12.0` est définie dans le code.
   - **Impact** : La zone morte autour de la verticale pour la rotation de la main ne peut pas être ajustée via la configuration (`ihr_config.json`). Si le tremblement de la caméra ou de la main nécessite un seuil différent, il faut modifier le code source, ce qui viole la règle R0 (aucune valeur numérique codée en dur pour les seuils).

2. **Chemin codé en dur / Couplage fort (R1, R14)** - `code/chemin_sans_nav2.py`, ligne 53.
   - **Problème** : L'ajout de `sys.path` pointe explicitement vers `Lab1/code` (`Path(__file__).resolve().parent.parent.parent / "Lab1" / "code"`).
   - **Impact** : Ce module suppose une structure de répertoire spécifique du projet académique. Si le module est déplacé ou si la structure change, l'import échouera silencieusement ou explicitement selon l'environnement. De plus, cela crée une dépendance directe vers un autre "devoir" qui devrait idéalement être gérée par un package ou une configuration de chemin plus robuste (R1 : pas de chemin codé en dur).

3. **Dépendance non déclarée potentielle / Import paresseux risqué** - `code/regleur.py`, ligne 155.
   - **Problème** : L'import de `ollama` est fait dans le constructeur (`__init__`) si le client n'est pas injecté.
   - **Impact** : Bien que ce soit un import paresseux, si la bibliothèque `ollama` n'est pas installée et qu'on tente de créer un `Regleur` sans injecter un client factice (comme dans les tests), l'erreur `ModuleNotFoundError` ne sera levée qu'à l'instantiation, et non à l'import du module. Cela complique le diagnostic si l'utilisateur oublie d'installer la dépendance. Selon les conventions, les dépendances doivent être dans `requirements.txt` (ce qui est probablement le cas), mais le risque d'erreur tardive reste un point de vigilance pour l'expérience utilisateur.

4. **Fonction `main` non testée / Chemin d'erreur non couvert** - `code/object_node.py`, `code/gesture_node.py`, `code/arbiter_node.py`.
   - **Problème** : Les fonctions `main()` gèrent `KeyboardInterrupt` et ferment les ressources, mais ce chemin spécifique (interruption utilisateur) est difficile à tester de manière unitaire sans mocks complexes de `rclpy`.
   - **Impact** : Si une exception survient pendant `node.close()` ou `rclpy.shutdown()`, le code de sortie pourrait ne pas être propre ou des ressources pourraient rester ouvertes. Les tests actuels (`test_noeuds_projet.py`) semblent se concentrer sur la logique de décision et la publication, moins sur le cycle de vie complet du processus.

5. **Silent Fallback potentiel dans `_scalaire` et `_coordonnees`** - `code/object_tracker.py`, lignes 132-150.
   - **Problème** : Les fonctions `_scalaire` et `_coordonnees` tentent plusieurs méthodes d'extraction de valeur (`.item()`, indexation, conversion float). Si aucune ne réussit ou si la valeur est inattendue, certaines branches peuvent échouer silencieusement ou lever une erreur difficile à interpréter (ex: `TypeError` sur `float(valeur)` si `valeur` est un objet complexe inattendu).
   - **Impact** : En production, si YOLO change son format de retour ou si un plugin modifie les résultats, le crash sera moins explicite qu'une vérification stricte du type attendu. R8 (pas de fallback silencieux) suggère d'être plus strict sur les types attendus.

6. **Gestion des erreurs dans `FilVocal.run`** - `code/projet_turtle.py`, ligne 128.
   - **Problème** : La méthode `run` du fil vocal capture toutes les exceptions (`except Exception as exc`) et les stocke dans `self.erreur`.
   - **Impact** : Cela empêche le fil de s'arrêter brutalement, ce qui est bien, mais cela signifie que les erreurs de logique (ex: `KeyError` dans la config, `TypeError` dans l'appel à l'LLM) seront masquées dans la variable `erreur` et ne seront visibles que si l'utilisateur lit le résumé JSON ou l'affichage. Il n'y a pas de log critique immédiat (ex: `logging.error`) qui alerte l'opérateur en temps réel que la modalité vocale est morte.

7. **Absence de validation de la configuration `topics`** - `code/arbiter_node.py`, `code/object_node.py`.
   - **Problème** : Les noeuds accèdent à `self._topics["target_topic"]`, `self._topics["gesture_topic"]`, etc., sans vérifier que ces clés existent.
   - **Impact** : Si la configuration `ihr_config.json` est incomplète (clé manquante), une `KeyError` sera levée à l'instantiation du noeud. Bien que ce soit un échec explicite, l'erreur ne nomme pas nécessairement la section de configuration manquante de manière claire pour l'utilisateur final (R3 : erreur explicite nommant la clé et le fichier).

8. **`chemin_sans_nav2.py` : `sleep` injecté mais pas vérifié** - `code/chemin_sans_nav2.py`, ligne 125.
   - **Problème** : La fonction `aller_a_pose` appelle `sleep(periode)` pour respecter la période de contrôle.
   - **Impact** : Si `sleep` est injecté comme une fonction nulle dans les tests (pour accélérer), la logique de contrôle est validée, mais en production, si `time.sleep` est bloqué ou si le système est surchargé, la précision du contrôle (gains PID, etc.) peut se dégrader sans avertissement. C'est un risque de performance plutôt que de bug logique, mais il mérite d'être noté.

9. **`gesture_commands.py` : `ZONE_MORTE_DEG` utilisé sans configuration** - `code/gesture_commands.py`, ligne 125.
   - **Problème** : La constante `ZONE_MORTE_DEG` est utilisée directement dans `reconnaitre`.
   - **Impact** : Comme noté au point 1, cela empêche l'ajustement fin du comportement de la main sans recompiler/éditer le code.

10. **`arbiter_node.py` : `nom_action_depuis_twist` dépend de la config `actions`** - `code/arbiter_node.py`, ligne 85.
    - **Problème** : La fonction lève une `KeyError` si les actions de base ne sont pas dans la config.
    - **Impact** : C'est un bon comportement (R3), mais l'erreur ne précise pas que c'est la section `devoir2.actions` qui est en cause, ce qui peut être confus si l'utilisateur a une config partiellement remplie.
