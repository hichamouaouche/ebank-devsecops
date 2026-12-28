#!/usr/bin/env python3
"""Résume les SBOM CycloneDX : composants, dépendances directes et transitives, vulnérabilités trouvées.

usage : sbom_resume.py <dossier des rapports>
"""
import collections
import glob
import json
import os
import sys


def main():
    dossier = sys.argv[1]
    lignes = []
    for chemin in sorted(glob.glob(os.path.join(dossier, "sbom", "*.cdx.json"))):
        nom = os.path.basename(chemin)[:-len(".cdx.json")]
        with open(chemin, encoding="utf-8") as f:
            sbom = json.load(f)
        bibliotheques = [c for c in sbom.get("components", []) if c.get("type") == "library"]
        directes = 0
        arbre = os.path.join(dossier, "trees", nom + ".txt")
        if os.path.exists(arbre):
            with open(arbre, encoding="utf-8") as f:
                directes = sum(1 for l in f if l.startswith(("+- ", "\\- ")) and not l.rstrip().endswith(":test"))
        rapport = os.path.join(dossier, "sbom-vulns", nom + ".json")
        compte = collections.Counter()
        with open(rapport, encoding="utf-8") as f:
            for r in json.load(f).get("Results") or []:
                for v in r.get("Vulnerabilities") or []:
                    compte[v.get("Severity", "UNKNOWN")] += 1
        vulns = " ".join(f"{k}={v}" for k, v in sorted(compte.items())) or "aucune"
        direct = f" | directes (Maven) : {directes}" if directes else ""
        lignes.append(f"{nom} | CycloneDX {sbom.get('specVersion')} | {len(bibliotheques)} composants{direct} | vulnérabilités : {vulns}")

    if not lignes:
        print("::error title=SBOM::aucun SBOM produit")
        return 1
    print("::notice title=SBOM CycloneDX::" + "%0A".join(lignes))
    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            f.write("## SBOM CycloneDX\n\n" + "".join(f"- {l}\n" for l in lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
