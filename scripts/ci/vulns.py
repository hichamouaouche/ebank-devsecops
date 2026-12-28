#!/usr/bin/env python3
"""Résume les rapports Trivy (dépendances, images, Dockerfiles) et construit la matrice de priorisation.

usage : vulns.py <dossier des rapports> [--images] [--bloquer]

--images : le dossier ne contient que des rapports d'images.

Priorité :
  P1  exploitation connue (CISA KEV), ou EPSS >= 0,10, ou CRITICAL avec correctif
  P2  CRITICAL sans correctif, ou HIGH avec correctif
  P3  le reste
--bloquer : échoue s'il existe une vulnérabilité CRITICAL (ou présente dans KEV) qui a un correctif,
            un défaut de Dockerfile HIGH ou CRITICAL (rapport config.json s'il est présent),
            ou si la liste KEV ne peut pas être chargée.
"""
import collections
import csv
import glob
import json
import os
import sys
import urllib.request

NIVEAUX = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
EPSS = "https://api.first.org/data/v1/epss?cve="


def charger(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def score_cvss(v):
    cvss = v.get("CVSS") or {}
    for source in ("nvd", "ghsa", "redhat"):
        s = cvss.get(source) or {}
        for cle in ("V3Score", "V40Score"):
            if s.get(cle):
                return s[cle]
    return ""


def dependances_directes(dossier):
    """Par service : artefacts au premier niveau de l'arbre Maven."""
    directes = collections.defaultdict(set)
    for chemin in glob.glob(os.path.join(dossier, "trees", "*.txt")):
        service = os.path.basename(chemin)[:-4]
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                if ligne.startswith(("+- ", "\\- ")):
                    groupe, artefact = ligne[3:].strip().split(":")[:2]
                    directes[service].add(f"{groupe}:{artefact}")
    return directes


def vulnerabilites(rapport):
    for resultat in rapport.get("Results") or []:
        for v in resultat.get("Vulnerabilities") or []:
            yield resultat, v


def collecter(dossier, images_seules=False):
    directes = dependances_directes(dossier)
    lignes = {}
    chemins = [] if images_seules else [os.path.join(dossier, n) for n in ("deps-java.json", "deps-npm.json")]
    images = sorted(glob.glob(os.path.join(dossier, "image-*.json")))
    if images_seules and not images:
        raise FileNotFoundError("aucun rapport d'image")
    chemins += images
    for chemin in chemins:
        rapport = charger(chemin)  # rapport absent : l'erreur arrête le job (blocage par défaut)
        nom = os.path.basename(chemin)[:-5]
        for resultat, v in vulnerabilites(rapport):
            if nom.startswith("image-"):
                source = "système" if resultat.get("Class") == "os-pkgs" else "image-applicatif"
                service = nom[len("image-"):]
            elif nom == "deps-java":
                source = "maven"
                service = (v.get("PkgPath") or "?").split(".jar")[0].split("/")[0]
            else:
                source, service = "npm", "front"
            cle = (source, v["VulnerabilityID"], v["PkgName"], v.get("InstalledVersion", ""))
            ligne = lignes.setdefault(cle, {
                "source": source, "cve": v["VulnerabilityID"], "paquet": v["PkgName"],
                "version": v.get("InstalledVersion", ""), "severite": v.get("Severity", "UNKNOWN"),
                "cvss": score_cvss(v), "correctif": v.get("FixedVersion", ""), "services": set(), "lien": set(),
            })
            ligne["services"].add(service)
            if source == "maven":
                ligne["lien"].add("directe" if v["PkgName"] in directes.get(service, ()) else "transitive")
    return list(lignes.values())


def enrichir(lignes):
    """CISA KEV (exploitation connue) et EPSS (probabilité d'exploitation). Seuls des numéros CVE sont envoyés."""
    cves = sorted({l["cve"] for l in lignes if l["cve"].startswith("CVE-")})
    kev, epss, etat = set(), {}, []
    try:
        with urllib.request.urlopen(KEV, timeout=60) as r:  # nosemgrep : adresse constante (CISA)
            kev = {x["cveID"] for x in json.load(r)["vulnerabilities"]}
        etat.append(f"KEV chargé ({len(kev)} entrées)")
    except Exception as e:  # source externe indisponible : on le signale au lieu d'inventer
        etat.append(f"KEV indisponible ({type(e).__name__})")
    try:
        for i in range(0, len(cves), 80):
            with urllib.request.urlopen(EPSS + ",".join(cves[i:i + 80]), timeout=60) as r:  # nosemgrep : hôte constant, seuls des numéros CVE
                for x in json.load(r)["data"]:
                    epss[x["cve"]] = float(x["epss"])
        etat.append(f"EPSS chargé ({len(epss)} CVE)")
    except Exception as e:
        etat.append(f"EPSS indisponible ({type(e).__name__})")
    for l in lignes:
        l["kev"] = ("oui" if l["cve"] in kev else "non") if kev else "inconnu"
        l["epss"] = epss.get(l["cve"], "")
        crit, haut, corr = l["severite"] == "CRITICAL", l["severite"] == "HIGH", bool(l["correctif"])
        if l["kev"] == "oui" or (l["epss"] or 0) >= 0.10 or (crit and corr):
            l["priorite"] = "P1"
        elif crit or (haut and corr):
            l["priorite"] = "P2"
        else:
            l["priorite"] = "P3"
    return etat


def comptes(lignes):
    c = collections.Counter(l["severite"] for l in lignes)
    return " ".join(f"{n}={c[n]}" for n in NIVEAUX if c[n]) or "aucune"


def annoter(titre, textes, paquet=45, maximum=6):
    if not textes:
        textes = ["aucune"]
    for i in range(0, min(len(textes), paquet * maximum), paquet):
        detail = "\n".join(textes[i:i + paquet])
        detail = detail.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        suite = f" ({i // paquet + 1})" if len(textes) > paquet else ""
        print(f"::notice title={titre}{suite}::{detail}")


def ecrire(texte):
    chemin = os.environ.get("GITHUB_STEP_SUMMARY")
    if chemin:
        with open(chemin, "a", encoding="utf-8") as f:
            f.write(texte)


def main():
    dossier = sys.argv[1]
    bloquer = "--bloquer" in sys.argv
    lignes = collecter(dossier, "--images" in sys.argv)
    etat = enrichir(lignes)
    lignes.sort(key=lambda l: (l["priorite"], NIVEAUX.index(l["severite"]), -(l["epss"] or 0), l["paquet"], l["cve"]))

    deps = [l for l in lignes if l["source"] in ("maven", "npm")]
    colonnes = ["priorite", "source", "paquet", "version", "cve", "severite", "cvss", "epss", "kev",
                "correctif", "lien", "services"]
    with open(os.path.join(dossier, "matrice.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, colonnes)
        w.writeheader()
        for l in lignes:
            w.writerow({**l, "lien": "+".join(sorted(l["lien"])), "services": " ".join(sorted(l["services"]))})

    print("::notice title=Sources d'exploitation::" + ", ".join(etat))
    def court(l):
        lien = "+".join(sorted(l["lien"])) or "-"
        epss = f"{l['epss']:.3f}" if l["epss"] != "" else "?"
        return (f"{l['priorite']}|{l['severite']}|{l['cve']}|{l['paquet']}|{l['version']}|fix={l['correctif'] or 'aucun'}"
                f"|cvss={l['cvss']}|epss={epss}|kev={l['kev']}|{lien}|{len(l['services'])} service(s)")

    if "--images" not in sys.argv:
        annoter("Dépendances : total", [f"{len(deps)} vulnérabilités distinctes : {comptes(deps)}",
                f"maven : {comptes([l for l in deps if l['source'] == 'maven'])}",
                f"npm : {comptes([l for l in deps if l['source'] == 'npm'])}"])

        graves = [court(l) for l in deps if l["severite"] in ("CRITICAL", "HIGH")]
        annoter("Dépendances CRITICAL et HIGH", graves)
        annoter("Dépendances MEDIUM et LOW", [court(l) for l in deps if l["severite"] not in ("CRITICAL", "HIGH")], maximum=1)

    images = []
    for chemin in sorted(glob.glob(os.path.join(dossier, "image-*.json"))):
        nom = os.path.basename(chemin)[6:-5]
        sys_, app = [], []
        for resultat, v in vulnerabilites(charger(chemin)):
            (sys_ if resultat.get("Class") == "os-pkgs" else app).append({"severite": v.get("Severity", "UNKNOWN")})
        images.append(f"{nom} | système : {comptes(sys_)} | applicatif : {comptes(app)}")
    annoter("Images : vulnérabilités par image", images)
    graves_sys = [court(l) for l in lignes if l["source"] == "système" and l["severite"] in ("CRITICAL", "HIGH")]
    annoter("Images, paquets système CRITICAL et HIGH", graves_sys, maximum=3)

    config = os.path.join(dossier, "config.json")
    if os.path.exists(config):
        constats = [f"{r['Target']} | {m['Severity']} | {m['ID']} | {m['Title']}"
                    for r in charger(config).get("Results") or [] for m in r.get("Misconfigurations") or []]
        annoter("Dockerfiles : mauvaises configurations", constats)

    ecrire(f"## Dépendances : {len(deps)} vulnérabilités ({comptes(deps)})\n\n"
           "| Priorité | Sévérité | CVE | Paquet | Version | Correctif | CVSS | EPSS | KEV | Lien | Services |\n"
           "|" + "---|" * 11 + "\n")
    for l in deps:
        ecrire(f"| {l['priorite']} | {l['severite']} | {l['cve']} | {l['paquet']} | {l['version']} | "
               f"{l['correctif'] or 'aucun'} | {l['cvss']} | {l['epss']} | {l['kev']} | "
               f"{'+'.join(sorted(l['lien'])) or '-'} | {' '.join(sorted(l['services']))} |\n")
    ecrire("\n## Images\n\n" + "".join(f"- {i}\n" for i in images))

    if bloquer:
        bloquants = [l for l in lignes if l["correctif"] and (l["severite"] == "CRITICAL" or l["kev"] == "oui")]
        for l in bloquants[:10]:
            print(f"::error title=Porte vulnérabilités : {l['cve']}::{court(l)}")
        defauts = []
        if os.path.exists(config):
            defauts = [(r["Target"], m) for r in charger(config).get("Results") or []
                       for m in r.get("Misconfigurations") or [] if m["Severity"] in ("CRITICAL", "HIGH")]
        for cible, m in defauts:
            print(f"::error title=Porte Dockerfile : {m['ID']}::{m['Severity']} dans docker/{cible} : {m['Title']}")
        # Sans la liste KEV, un des deux critères ne peut pas être évalué : la porte reste fermée
        sans_kev = any(e.startswith("KEV indisponible") for e in etat)
        if sans_kev:
            print("::error title=Porte vulnérabilités::liste CISA KEV indisponible, relancer le job")
        if bloquants or defauts or sans_kev:
            print(f"Porte vulnérabilités FERMÉE : {len(bloquants) + len(defauts)} résultat(s) bloquant(s).")
            return 1
        print("Porte vulnérabilités ouverte.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
