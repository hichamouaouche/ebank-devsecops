# Pipeline CI/CD, durcissement et provenance

Fichiers : [`ci.yml`](../.github/workflows/ci.yml) et [`security.yml`](../.github/workflows/security.yml).

## 1. Architecture

```mermaid
flowchart LR
    P["push"] --> B["Java : mvn verify<br/>8 services"]
    P --> F["Angular : tests, build"]
    P --> C["Docker Compose"]
    P --> S["Portes : Semgrep, Gitleaks,<br/>Trivy et SBOM"]
    B --> I["Images : construction,<br/>scan, porte"]
    F --> I
    C --> I
    S --> I
    B --> A["Attestation des jar<br/>(main)"]
    S --> A
    A --> V["Vérification gh<br/>+ jar modifié"]
    I --> G["Publication GHCR<br/>(main)"]
    V --> G
```

Sur une pull request vers `main`, `security.yml` s'exécute seul et `ci.yml` construit et analyse les images sans
rien publier.

## 2. Durcissement

| Mesure | Mise en œuvre | Menace (STRIDE) |
|---|---|---|
| Lecture seule par défaut | `permissions: contents: read` au niveau du workflow | M3, M7 |
| Droits d'écriture isolés | `packages: write` sur la seule publication ; `id-token` et `attestations: write` sur la seule attestation | M3 |
| Actions fixées par SHA de commit | toutes les actions tierces | M4 |
| Outils vérifiés par empreinte | Trivy et Syft (empreinte dans le dépôt), Gitleaks (fichier d'empreintes de l'éditeur) | M4, M5 |
| Événements séparés | `pull_request` et jamais `pull_request_target` ; publication sur push de `main` uniquement | M3, M7, M12 |
| Portes avant publication | la publication attend les analyses, les images et la vérification de provenance (`needs`) | M5, M6, M11 |
| Image publiée = image analysée | `docker save` puis `docker load`, sans reconstruction | M8 |
| Exécutions concurrentes | les exécutions devenues inutiles sont annulées, sauf sur `main` | M12 |
| Secrets | aucun secret enregistré : `.env` généré à la volée, publication avec `GITHUB_TOKEN` | M6 |

**Protection de branche** : activée sur `main` le 28/12/2026 (Settings, Branches).

| Réglage | Valeur |
|---|---|
| Pull request obligatoire avant fusion | oui |
| Contrôles obligatoires | `SAST (Semgrep)`, `Secrets (Gitleaks)`, `Dépendances et SBOM (Trivy, Syft)` |
| Approbation obligatoire | non : le propriétaire fusionne seul |
| Contournement par un administrateur | interdit |
| Réécriture (force push) et suppression de `main` | interdites |

Une pull request dont l'un de ces trois contrôles est rouge ne peut plus être fusionnée. Les tests Java et Angular et
le scan des images, exécutés par `ci.yml`, ne sont pas obligatoires : s'ils échouent, la fusion reste possible et seule
la publication sur `main` est bloquée. La relecture par un autre membre reste
une règle d'équipe, que GitHub n'impose pas ici.

### Rejouer les contrôles sur son poste

[`scripts/analyser.sh`](../scripts/analyser.sh) installe les outils aux versions de la CI et lance Semgrep,
Gitleaks, la construction des jar, les SBOM, Trivy et les portes ; avec `--images`, il analyse aussi les images.
Exécuté le 28/12/2026 sans `--images` : toutes les portes ouvertes. Prévoir environ 3 Go dans `~/.cache`.

## 3. Provenance des artefacts

Le job `provenance` signe une attestation (`actions/attest-build-provenance`) pour les huit jar construits sur
`main`. Le job `verification` la contrôle avec [`verifier-provenance.sh`](../scripts/ci/verifier-provenance.sh).

```bash
gh run download <id> --pattern 'jar-*' --dir dist
gh attestation verify dist/jar-credit-service/credit-service-0.0.1-SNAPSHOT.jar \
  --repo hichamouaouche/ebank-devsecops \
  --signer-workflow hichamouaouche/ebank-devsecops/.github/workflows/ci.yml
```

Identité constatée (run 52283730709) :

| Champ | Valeur |
|---|---|
| Dépôt | `https://github.com/hichamouaouche/ebank-devsecops` |
| Workflow signataire | `.github/workflows/ci.yml@refs/heads/main` |
| Commit | `5663369576e510ab507d5b905ebbdf38e2e4a068` |
| Émetteur | `https://token.actions.githubusercontent.com` |
| Exécuteur | hébergé par GitHub |

### Scénario : artefact modifié après sa construction

- **Risque** : un jar remplacé entre sa construction et son déploiement.
- **Outil** : `gh attestation verify`.
- **Procédure** : ajout d'un octet à une copie d'un jar vérifié.
- **Résultat observé** (runs 52277516557 et 52283730709) : original accepté, copie refusée (HTTP 404 : aucune
  attestation n'existe pour cette empreinte).
- **Impact évité** : déploiement d'un code que le pipeline n'a pas produit.
- **Prévention** : vérifier l'attestation avant tout déploiement.
- **Retest** : la vérification est rejouée à chaque push sur `main`.

## 4. Sigstore, Cosign et SLSA

- **Sigstore** : signature sans clé à gérer. Le workflow prouve son identité par un jeton OIDC, l'autorité Fulcio
  délivre un certificat de courte durée et le journal public Rekor enregistre la signature. Les attestations GitHub
  d'un dépôt public s'appuient sur ce service.
- **Cosign** : outil en ligne de commande de Sigstore pour signer et vérifier des images et des fichiers. Il n'est pas
  utilisé ici ; il serait le complément naturel pour signer les images de GHCR.
- **SLSA** : niveaux d'exigences sur la construction. Une attestation produite par un service de build hébergé et
  signée correspond au niveau Build L2 ; le niveau L3 demande en plus d'isoler la construction, par exemple dans un
  workflow réutilisable.

## 5. Limites

- Seuls les jar sont attestés, pas les images publiées sur GHCR.
- Le script de vérification s'exécute dans le même workflow que l'attestation ; une vérification hors de GitHub
  (commandes ci-dessus) reste la référence avant un déploiement.
- La publication peut échouer sur une coupure du registre (run 52281035788, image du front) : elle réessaie trois fois.
- Les règles Semgrep du registre et le paquet Semgrep ne sont pas fixés par empreinte.
- Semgrep n'analyse qu'en partie `ci.yml` (ligne 35) et trois templates Angular (`customers.html`,
  `applications.html`, `telegram-link.html`) : une règle peut y manquer un défaut.
- Les images tierces (PostgreSQL, Kafka, Keycloak) ne sont pas analysées, et le fichier Compose publie
  les ports de Kafka (sans authentification) et de PostgreSQL sur la machine hôte.
