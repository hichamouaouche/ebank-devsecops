# Modélisation des menaces de la chaîne logicielle (STRIDE)

Périmètre : tout ce qui transforme le code d'E-Bank en images publiées, à l'état initial du dépôt (étiquette `baseline`).

## 1. Processus de développement et de livraison

```mermaid
flowchart LR
    subgraph Z1["Zone 1 : postes des développeurs"]
        DEV["Développeurs<br/>(3 comptes GitHub)"]
        LOC["Fichiers locaux<br/>application-local.properties"]
    end
    subgraph Z2["Zone 2 : GitHub (dépôt public)"]
        REPO[("Dépôt Git")]
        PR["Pull Request"]
        CI["GitHub Actions<br/>runner éphémère"]
    end
    subgraph Z3["Zone 3 : sources tierces"]
        MVN["Maven Central"]
        NPM["Registre npm"]
        HUB["Images de base"]
        ACT["Actions tierces"]
    end
    subgraph Z4["Zone 4 : livraison"]
        GHCR[("GitHub Container Registry")]
        RUN["Poste d'exécution<br/>Docker Compose"]
    end
    DEV -->|git push| REPO
    REPO --> PR --> CI
    MVN --> CI
    NPM --> CI
    HUB --> CI
    ACT --> CI
    CI -->|JAR, images| GHCR
    GHCR -->|docker pull| RUN
    LOC -.->|monté à l'exécution| RUN
```

## 2. Actifs sensibles

| Id | Actif | Ce qu'il faut protéger |
|---|---|---|
| A1 | Code source et historique Git | intégrité |
| A2 | Workflows GitHub Actions | intégrité |
| A3 | Jeton `GITHUB_TOKEN` (droit d'écriture sur le registre) | confidentialité |
| A4 | Clés LLM, Telegram et Discord des fichiers locaux | confidentialité |
| A5 | Secrets de démonstration (Keycloak, base de données) | confidentialité |
| A6 | Dépendances Maven, npm et images de base | intégrité |
| A7 | JAR et images publiés | intégrité et provenance |

## 3. Frontières de confiance

| Frontière | Passage | Risque principal |
|---|---|---|
| F1 | Poste du développeur vers GitHub | compte compromis, secret poussé par erreur |
| F2 | Contribution (Pull Request) vers la branche `main` | code ou workflow malveillant accepté |
| F3 | Sources tierces vers le runner | dépendance, action ou image piégée |
| F4 | Runner vers le registre | publication d'un artefact non contrôlé |
| F5 | Registre vers l'exécution | substitution d'une image |

## 4. Surfaces d'attaque constatées à l'état initial

- `.github/workflows/ci.yml` : actions référencées par étiquette mobile (`@v3`, `@v4`, `@v6`) et pas de `permissions` au niveau du workflow.
- Images publiées sur `main` sans analyse de vulnérabilités, sans SBOM et sans attestation de provenance.
- Dockerfiles : images de base désignées par une étiquette mobile ; l'image du front garde l'utilisateur par défaut de Nginx.
- Branche `main` sans règle de protection (dépôt neuf).
- Secrets de démonstration versionnés : realm Keycloak, `application.properties`, fichiers Compose.
- `customer-service` et `ebank-service` accessibles sans jeton sur leurs ports ; CORS `*` sur la passerelle.

## 5. Matrice des menaces

Vraisemblance (V) et impact (I) de 1 (faible) à 3 (fort). Risque = V × I.

| Id | STRIDE | Menace | Actif | V | I | Risque | Contrôle prévu |
|---|---|---|---|---|---|---|---|
| M1 | Spoofing | Commit poussé avec le compte volé d'un membre ou un auteur usurpé | A1 | 2 | 3 | 6 | 2FA, protection de `main`, revue des PR |
| M2 | Tampering | Modification non autorisée du code source | A1 | 2 | 3 | 6 | Pull Request obligatoire, tests et analyses bloquants |
| M3 | Tampering | Modification du pipeline pour exfiltrer le jeton ou publier un artefact piégé | A2, A3 | 2 | 3 | 6 | `permissions` minimales, revue des workflows, pas de `pull_request_target` |
| M4 | Tampering | Action tierce dont l'étiquette est déplacée vers un code malveillant | A2, A3 | 2 | 3 | 6 | Actions fixées par SHA de commit |
| M5 | Tampering | Dépendance ou image de base vulnérable ou malveillante | A6 | 3 | 3 | 9 | Trivy, SBOM CycloneDX, mises à jour |
| M6 | Information disclosure | Fuite d'un secret dans le dépôt ou son historique | A4, A5 | 3 | 3 | 9 | Gitleaks bloquant, secrets hors Git, rotation |
| M7 | Information disclosure | Fuite d'un secret CI dans un journal ou vers une PR externe | A3 | 1 | 3 | 3 | Aucun secret sur les PR, `GITHUB_TOKEN` en lecture par défaut |
| M8 | Tampering | Substitution d'un artefact après sa construction | A7 | 2 | 3 | 6 | Empreintes et attestation de provenance vérifiée |
| M9 | Repudiation | Impossible de prouver d'où vient une image | A7 | 3 | 2 | 6 | Attestation liée au dépôt, au workflow et au commit |
| M10 | Elevation of privilege | Conteneur exécuté en root qui facilite une évasion | A7 | 2 | 2 | 4 | Utilisateur non privilégié, scan de configuration |
| M11 | Elevation of privilege | Défaut de code exploitable (injection, contrôle d'accès absent) | A1 | 2 | 3 | 6 | Semgrep, tests des droits |
| M12 | Denial of service | Pipeline détourné ou saturé par des contributions externes | A2 | 1 | 2 | 2 | Validation manuelle des workflows des nouveaux contributeurs |

## 6. Contrôles prioritaires

1. **Risque 9** : analyse des dépendances et des images (M5), détection bloquante des secrets (M6).
2. **Risque 6** : durcissement du pipeline (M3, M4), protection de `main` (M1, M2), provenance (M8, M9), SAST (M11).
3. **Risque 4 et moins** : conteneurs non privilégiés (M10), limites sur les contributions externes (M7, M12).
