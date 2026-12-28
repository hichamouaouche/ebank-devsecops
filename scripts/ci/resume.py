#!/usr/bin/env python3
"""Résume un rapport Semgrep ou Gitleaks : tableau dans le résumé du job et annotation GitHub.
Aucune valeur de secret n'est affichée (seulement la règle, le fichier et la ligne)."""
import collections
import json
import os
import sys


def lire(outil, chemin):
    with open(chemin, encoding="utf-8") as f:
        donnees = json.load(f)
    if outil == "semgrep":
        return [(r["extra"]["severity"], r["check_id"].split(".")[-1], r["path"], r["start"]["line"])
                for r in donnees["results"]]
    return [("SECRET", r["RuleID"], r["File"], r["StartLine"]) for r in donnees or []]


def main():
    outil, chemin = sys.argv[1], sys.argv[2]
    lignes = sorted(lire(outil, chemin))
    niveaux = collections.Counter(niveau for niveau, *_ in lignes)
    titre = f"{outil} : {len(lignes)} résultat(s) " + " ".join(f"{k}={v}" for k, v in sorted(niveaux.items()))

    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            f.write(f"## {titre}\n\n| Niveau | Règle | Fichier | Ligne |\n|---|---|---|---|\n")
            f.writelines(f"| {a} | {b} | {c} | {d} |\n" for a, b, c, d in lignes)

    detail = "\n".join(f"{a} | {b} | {c}:{d}" for a, b, c, d in lignes) or "aucun résultat"
    detail = detail.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::notice title={titre}::{detail}")


if __name__ == "__main__":
    main()
