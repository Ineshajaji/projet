"""
gesture_commands.py - Traduire les gestes de la main en consignes pour la tortue.

Projet de session. C'est ici que le DEVOIR 1 est reutilise : la decision "pouce leve"
et le comptage des doigts replies viennent de `thumb_detector`, sans une ligne
recopiee. Le Projet ajoute l'orientation de la main et l'arret d'urgence.

Fonctions pures, testables sans camera ni MediaPipe.

Vocabulaire gestuel
-------------------

    paume ouverte (0 doigt replie)  -> ARRET D'URGENCE, l'emporte sur tout
    pouce leve, une main            -> rotation, proportionnelle a l'inclinaison
    deux mains detectees            -> avance
    autre                           -> aucune consigne, la modalite se tait

Ce que faisait le rendu Projet2
-------------------------------
`banano.py` calculait l'orientation de la main entre le bout du pouce et la base de
l'auriculaire, puis ecrivait `cmd.angular.z = angle` : l'angle EN RADIANS devenait
directement une vitesse angulaire. Une main inclinee d'un quart de tour commandait
donc 1,57 rad/s, et une main a l'envers 3,14 rad/s. Il n'y avait ni gain, ni
saturation, ni zone morte, si bien que la tortue tournait en permanence des qu'une
main etait vue, meme immobile et droite.

Trois corrections ici : un gain et une saturation lus dans la configuration, une zone
morte autour de la verticale pour qu'une main a peu pres droite ne commande rien, et
un arret d'urgence qui n'existait dans aucun rendu.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

# Le Devoir 1 est reutilise tel quel : c'est l'integration que le Projet demande.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "Devoir1" / "code"))

from ihr_ros.backends.base import Twist  # noqa: E402
from ihr_ros.geometry import angle_between  # noqa: E402

from thumb_detector import (  # noqa: E402
    PINKY_MCP,
    THUMB_TIP,
    analyse_hand,
    count_folded_fingers,
    hand_metrics,
    to_pixels,
)

#: Zone morte autour de la verticale, en degres. En deca, la main est jugee droite
#: et ne commande aucune rotation. Sans elle, la main tremble et la tortue aussi.
ZONE_MORTE_DEG = 12.0

#: Vecteur vertical ascendant du repere image.
IMAGE_UP = (0.0, -1.0)


@dataclass(frozen=True)
class Geste:
    """Geste reconnu sur une trame."""

    nom: str
    twist: Twist
    urgence: bool = False
    detail: str = ""

    def describe(self) -> str:
        """Ligne courte pour l'affichage tete haute."""
        marque = "URGENCE " if self.urgence else ""
        return f"{marque}{self.nom}{' - ' + self.detail if self.detail else ''}"


def inclinaison_main(landmarks: Sequence[Any],
                     image_width: int,
                     image_height: int,
                     min_vector_norm: float) -> float | None:
    """
    --------------------------------------------------------------------------
    Purpose:
        Mesurer l'inclinaison de la main par rapport a la verticale, SIGNEE, en
        degres. Positif quand la main penche vers la gauche de l'image, ce qui
        commandera une rotation a gauche.

        Le vecteur choisi va de la base de l'auriculaire au bout du pouce, comme
        dans le rendu Projet2 : il traverse la paume et reste stable quand les
        doigts bougent.

    Inputs:
        landmarks (Sequence): 21 points de repere normalises
        image_width (int): largeur de l'image, pixels
        image_height (int): hauteur de l'image, pixels
        min_vector_norm (float): norme sous laquelle le vecteur est degenere

    Outputs:
        angle (float | None): angle signe en degres, None si degenere
    --------------------------------------------------------------------------
    """
    points = to_pixels(landmarks, image_width, image_height)
    base = points[PINKY_MCP]
    pointe = points[THUMB_TIP]
    vecteur = (pointe[0] - base[0], pointe[1] - base[1])

    amplitude = angle_between(vecteur, IMAGE_UP, min_vector_norm)
    if amplitude is None:
        return None

    # Le produit vectoriel en 2D donne le SENS. `angle_between` rend une amplitude
    # non signee, qui ne distingue pas une main penchee a gauche d'une main penchee
    # a droite : sans ce signe, la tortue tournerait toujours du meme cote.
    croix = vecteur[0] * IMAGE_UP[1] - vecteur[1] * IMAGE_UP[0]
    signe = -1.0 if croix > 0 else 1.0
    return math.degrees(amplitude) * signe


def reconnaitre(hands_landmarks: Sequence[Sequence[Any]],
                image_width: int,
                image_height: int,
                devoir1_cfg: dict[str, Any],
                projet_cfg: dict[str, Any]) -> Geste | None:
    """
    --------------------------------------------------------------------------
    Purpose:
        Reconnaitre le geste d'une trame et en faire une consigne.

        L'ordre d'evaluation EST la regle de securite : la paume ouverte est
        cherchee en premier, sur TOUTES les mains, avant tout autre geste. Un
        arret d'urgence que l'on ne verifie qu'en dernier n'en est pas un.

    Inputs:
        hands_landmarks (Sequence): une entree de 21 points par main detectee
        image_width (int): largeur de l'image, pixels
        image_height (int): hauteur de l'image, pixels
        devoir1_cfg (dict): section devoir1, pour la decision "pouce leve"
        projet_cfg (dict): section projet, pour les gains et les seuils

    Outputs:
        geste (Geste | None): geste reconnu, None si aucun
    --------------------------------------------------------------------------
    """
    if not hands_landmarks:
        return None

    # Regle de securite : l'arret d'urgence (paume ouverte) est cherche en premier
    # sur toutes les mains.
    seuils_paume = projet_cfg.get("gesture_open_hand_fingers", 0)
    for main in hands_landmarks:
        points = to_pixels(main, image_width, image_height)
        nb_doigts_replies = count_folded_fingers(points, hand_metrics(points))
        if nb_doigts_replies == seuils_paume:
            return Geste(
                nom="paume_ouverte",
                twist=Twist(0.0, 0.0),
                urgence=True,
                detail="Arret d'urgence"
            )

    # Sinon, au moins le nombre de mains requis pour l'avance
    nb_mains_avance = projet_cfg.get("gesture_go_hands", 2)
    if len(hands_landmarks) >= nb_mains_avance:
        vitesse_lineaire = min(
            projet_cfg.get("linear_speed", 0.0),
            projet_cfg.get("vitesse_lineaire_max", 0.0)
        )
        return Geste(
            nom="avance",
            twist=Twist(vitesse_lineaire, 0.0),
            urgence=False
        )

    # Sinon, une main avec le pouce leve pour la rotation
    for main in hands_landmarks:
        analyse = analyse_hand(main, image_width, image_height, devoir1_cfg)
        if analyse.is_up:
            angle_deg = inclinaison_main(
                main,
                image_width,
                image_height,
                devoir1_cfg.get("min_vector_norm", 0.0)
            )
            if angle_deg is None:
                continue

            if abs(angle_deg) < ZONE_MORTE_DEG:
                return Geste(
                    nom="pouce_leve_neutre",
                    twist=Twist(0.0, 0.0),
                    urgence=False
                )
            else:
                angle_rad = math.radians(angle_deg)
                gain = projet_cfg.get("angular_gain", 1.0)
                vitesse_angulaire = gain * angle_rad
                vitesse_max = projet_cfg.get("vitesse_angulaire_max", 1.0)
                vitesse_angulaire = max(-vitesse_max, min(vitesse_max, vitesse_angulaire))
                return Geste(
                    nom="pouce_leve_rotation",
                    twist=Twist(0.0, vitesse_angulaire),
                    urgence=False
                )

    return None
