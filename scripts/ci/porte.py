#!/usr/bin/env python3
"""Porte de sécurité : le job échoue si le rapport contient un résultat bloquant.

- Semgrep  : toute règle de sévérité ERROR (ou HIGH / CRITICAL) ;
- Gitleaks : tout secret qui n'est pas couvert par une exception documentée.

Un rapport absent ou illisible bloque aussi : en cas de doute, on n'accepte pas.
Voir docs/politique-securite.md.
"""
import sys

from resume import lire

BLOQUANTS = {"ERROR", "HIGH", "CRITICAL", "SECRET"}


def main():
    outil, chemin = sys.argv[1], sys.argv[2]
    try:
        resultats = lire(outil, chemin)
    except (OSError, ValueError, KeyError, TypeError) as erreur:
        print(f"::error title=Porte {outil}::rapport illisible ({type(erreur).__name__}), blocage par défaut")
        return 1

    bloquants = sorted(r for r in resultats if r[0] in BLOQUANTS)
    for niveau, regle, fichier, ligne in bloquants:
        print(f"::error file={fichier},line={ligne},title=Porte {outil} : {regle}::{niveau} dans {fichier}:{ligne}")

    if bloquants:
        print(f"Porte {outil} FERMÉE : {len(bloquants)} résultat(s) bloquant(s).")
        return 1
    print(f"Porte {outil} ouverte : aucun résultat bloquant ({len(resultats)} résultat(s) non bloquant(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
