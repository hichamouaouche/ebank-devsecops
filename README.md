<p align="center">
  <img src="docs/images/uh2c.png" alt="Université Hassan II de Casablanca" height="110">
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/images/enset.png" alt="ENSET Mohammedia" height="100">
</p>

# E-Bank : DevSecOps et sécurité de la chaîne d'approvisionnement logicielle

[![CI/CD](https://github.com/hichamouaouche/ebank-devsecops/actions/workflows/ci.yml/badge.svg)](https://github.com/hichamouaouche/ebank-devsecops/actions/workflows/ci.yml)

**Projet de module n° 2 : Sécurité des applications**<br>
Master Systèmes Distribués et Intelligence Artificielle · ENSET Mohammedia · Année universitaire 2026-2027

| Réalisé par | Domaine |
|---|---|
| Hicham Ouaouche | Modélisation des menaces, SAST et détection de secrets |
| Ait El Mahjoub Abdessamad | Pipeline CI/CD, durcissement et provenance |
| Ilyas Moussnaoui | Dépendances, SBOM et conteneurs |

**Encadré par :** Pr. Abdelmajid BOUSSELHAM

> Toutes les données sont fictives. L'application contient des limites de sécurité connues : elle ne doit pas être exposée publiquement.

Documents détaillés : [modèle de menaces](docs/modele-menaces.md) · [politique de sécurité du pipeline](docs/politique-securite.md) · [SAST et secrets](docs/analyse-code-et-secrets.md) · [dépendances, SBOM et conteneurs](docs/dependances-images-sbom.md) · [pipeline et provenance](docs/pipeline.md)

## Vidéos de démonstration

Cliquer sur un aperçu ou un titre pour ouvrir la vidéo (MP4, sans son). Les données montrées sont fictives.

| Aperçu | Vidéo | Contenu |
|---|---|---|
| <a href="demo/ebank-demo-scenarios-Hicham-OUAOUCHE-Ilyas-Moussnaoui-Ait-El-Mahjoub-Abdessamad.mp4"><img src="docs/images/video-scenarios.jpg" width="280" alt="Aperçu : Scénarios de l'application"></a> | **[Scénarios de l'application](demo/ebank-demo-scenarios-Hicham-OUAOUCHE-Ilyas-Moussnaoui-Ait-El-Mahjoub-Abdessamad.mp4)** (3 min 40) | Ouverture de compte, contrôle de conformité, crédit sous 100 000 MAD, dépôt par Telegram, double validation des gros crédits, audit, tableau de bord et assistant |
| <a href="demo/ebank-demo-live-Hicham-OUAOUCHE-Ilyas-Moussnaoui-Ait-El-Mahjoub-Abdessamad.mp4"><img src="docs/images/video-live.jpg" width="280" alt="Aperçu : Décisions en temps réel"></a> | **[Décisions en temps réel](demo/ebank-demo-live-Hicham-OUAOUCHE-Ilyas-Moussnaoui-Ait-El-Mahjoub-Abdessamad.mp4)** (53 s) | La cliente et le conseiller côte à côte : une demande acceptée, puis une refusée avec un motif obligatoire |
| <a href="demo/ebank-demo-pipeline-Hicham-OUAOUCHE-Ilyas-Moussnaoui-Ait-El-Mahjoub-Abdessamad.mp4"><img src="docs/images/video-pipeline.jpg" width="280" alt="Aperçu : Pipeline de sécurité"></a> | **[Pipeline de sécurité](demo/ebank-demo-pipeline-Hicham-OUAOUCHE-Ilyas-Moussnaoui-Ait-El-Mahjoub-Abdessamad.mp4)** (1 min 50) | `main` au vert, portes qui bloquent (Log4j, secret fictif) puis repassent au vert, vérification de la provenance |

## Résumé

Ce rapport présente la sécurisation du cycle de développement et de livraison d'**E-Bank**, une banque en ligne en microservices (Java, Spring Boot, Angular, Kafka, Keycloak). Les menaces de la chaîne logicielle sont d'abord modélisées avec la méthode STRIDE. Un pipeline GitHub Actions durci enchaîne ensuite l'analyse statique (Semgrep), la détection de secrets (Gitleaks), l'analyse des dépendances et des images (Trivy), la production d'un SBOM CycloneDX (Syft) et l'attestation de provenance des artefacts.

Cinq portes de sécurité bloquent une version défectueuse, ce que montrent six scénarios. À l'état initial, l'analyse relevait 46 vulnérabilités dans les dépendances ; après correction, aucune vulnérabilité connue n'est détectée. Les limites et les risques résiduels sont précisés.

**Mots-clés** : DevSecOps, chaîne d'approvisionnement logicielle, SAST, SCA, SBOM, provenance, GitHub Actions.

## Abstract

This report describes how the development and delivery process of E-Bank, a microservices online banking application, was secured. Supply chain threats are modelled with STRIDE. A hardened GitHub Actions pipeline runs static analysis, secret detection, dependency and container image scanning, CycloneDX SBOM generation and build provenance attestation. Security gates stop a defective version before delivery, as shown by six scenarios. The 46 dependency vulnerabilities found in the initial state were fixed, and no known vulnerability remains in the latest analysis.

**Keywords**: DevSecOps, software supply chain, SAST, SCA, SBOM, provenance, GitHub Actions.

## Sommaire

- [Vidéos de démonstration](#vidéos-de-démonstration)
- [1. Présentation du projet](#1-présentation-du-projet)
  - [1.1 Objectifs](#11-objectifs)
  - [1.2 Répartition des responsabilités](#12-répartition-des-responsabilités)
- [2. Architecture de l'application](#2-architecture-de-lapplication)
  - [2.1 Exigences minimales de l'application](#21-exigences-minimales-de-lapplication)
- [3. Architecture du pipeline](#3-architecture-du-pipeline)
  - [3.1 Durcissement](#31-durcissement)
  - [3.2 Protection de la branche main](#32-protection-de-la-branche-main)
- [4. Modélisation des menaces](#4-modélisation-des-menaces)
  - [4.1 Actifs sensibles](#41-actifs-sensibles)
  - [4.2 Frontières de confiance](#42-frontières-de-confiance)
  - [4.3 Matrice des menaces et traitement](#43-matrice-des-menaces-et-traitement)
- [5. Méthodologie](#5-méthodologie)
  - [5.1 Reproduire les résultats sur son poste](#51-reproduire-les-résultats-sur-son-poste)
- [6. Résultats SAST](#6-résultats-sast)
  - [6.1 Configuration](#61-configuration)
  - [6.2 État initial](#62-état-initial)
  - [6.3 Faux positifs](#63-faux-positifs)
  - [6.4 Après correction](#64-après-correction)
- [7. Résultats de détection des secrets](#7-résultats-de-détection-des-secrets)
  - [7.1 État initial](#71-état-initial)
  - [7.2 Analyse](#72-analyse)
  - [7.3 Solution de gestion des secrets](#73-solution-de-gestion-des-secrets)
- [8. Analyse des dépendances](#8-analyse-des-dépendances)
  - [8.1 Méthode](#81-méthode)
  - [8.2 État initial](#82-état-initial)
  - [8.3 Matrice de priorisation](#83-matrice-de-priorisation)
  - [8.4 Conditions d'exploitation des 34 CVE](#84-conditions-dexploitation-des-34-cve)
  - [8.5 Mise à jour et nouveau test](#85-mise-à-jour-et-nouveau-test)
- [9. Analyse des images Docker](#9-analyse-des-images-docker)
  - [9.1 Vulnérabilités avant et après](#91-vulnérabilités-avant-et-après)
  - [9.2 Durcissement des Dockerfiles](#92-durcissement-des-dockerfiles)
- [10. SBOM CycloneDX](#10-sbom-cyclonedx)
- [11. Provenance et vérification des artefacts](#11-provenance-et-vérification-des-artefacts)
  - [11.1 Sigstore, Cosign et SLSA](#111-sigstore-cosign-et-slsa)
- [12. Politique de sécurité du pipeline](#12-politique-de-sécurité-du-pipeline)
  - [12.1 Procédure en cas de blocage](#121-procédure-en-cas-de-blocage)
  - [12.2 Exceptions](#122-exceptions)
  - [12.3 Artefacts de sécurité](#123-artefacts-de-sécurité)
- [13. Scénarios de sécurité](#13-scénarios-de-sécurité)
  - [13.1 Défaut de code bloqué par la porte SAST](#131-défaut-de-code-bloqué-par-la-porte-sast)
  - [13.2 Secret bloqué par la porte secrets](#132-secret-bloqué-par-la-porte-secrets)
  - [13.3 Dépendance vulnérable bloquée](#133-dépendance-vulnérable-bloquée)
  - [13.4 Dockerfile en root bloqué](#134-dockerfile-en-root-bloqué)
  - [13.5 Image vulnérable bloquée](#135-image-vulnérable-bloquée)
  - [13.6 Artefact modifié après sa construction](#136-artefact-modifié-après-sa-construction)
- [14. Corrections réalisées](#14-corrections-réalisées)
- [15. Résultats avant et après](#15-résultats-avant-et-après)
- [16. Limites et risques résiduels](#16-limites-et-risques-résiduels)
- [17. Conclusion](#17-conclusion)
- [Annexe : guide d'utilisation de l'application](#annexe--guide-dutilisation-de-lapplication)
  - [A.1 Prérequis](#a1-prérequis)
  - [A.2 Lancement](#a2-lancement)
  - [A.3 Configuration de Kafka](#a3-configuration-de-kafka)
  - [A.4 Comptes de démonstration (Keycloak, realm ebank)](#a4-comptes-de-démonstration-keycloak-realm-ebank)
  - [A.5 API (via la Gateway)](#a5-api-via-la-gateway)
  - [A.6 Sécurité de l'application](#a6-sécurité-de-lapplication)
  - [A.7 Parcours Telegram (MCP)](#a7-parcours-telegram-mcp)
  - [A.8 Scénarios fonctionnels à tester](#a8-scénarios-fonctionnels-à-tester)
  - [A.9 Extension choisie : journal d'audit](#a9-extension-choisie--journal-daudit)
  - [A.10 Structure du dépôt](#a10-structure-du-dépôt)
  - [A.11 Tests](#a11-tests)

<details>
<summary><strong>Liste des abréviations</strong></summary>

| Abréviation | Signification |
|---|---|
| API / REST | interface de programmation accessible par HTTP |
| CI/CD | intégration et livraison continues |
| CRUD | créer, lire, modifier, supprimer |
| CVE | identifiant public d'une vulnérabilité |
| CVSS | note de gravité d'une vulnérabilité, de 0 à 10 |
| EPSS | probabilité qu'une vulnérabilité soit exploitée |
| GHCR | registre d'images de GitHub |
| JWT | jeton d'authentification signé |
| KEV | liste CISA des vulnérabilités activement exploitées |
| MCP | protocole qui expose des outils à un assistant |
| OIDC | protocole d'authentification OpenID Connect |
| OWASP | organisation de référence pour la sécurité des applications |
| SAST | analyse statique de la sécurité du code |
| SBOM | inventaire des composants d'un logiciel |
| SCA | analyse des composants et dépendances |
| SHA | empreinte qui identifie un contenu |
| SLSA | référentiel de sécurité de la chaîne de production |
| STRIDE | méthode de modélisation des menaces |

</details>

## 1. Présentation du projet

La sécurité d'une application ne se limite pas à son code : elle dépend aussi de ses dépendances, des secrets qu'il manipule, du pipeline qui construit les artefacts et des images qui les exécutent. Ce projet intègre des contrôles de sécurité dans le cycle de développement d'**E-Bank**, une banque en ligne en microservices réalisée dans un module précédent et reprise ici comme cible.

### 1.1 Objectifs

- Modéliser les menaces qui pèsent sur la chaîne de livraison (STRIDE).
- Mettre en place un pipeline CI/CD durci avec GitHub Actions.
- Détecter les défauts du code (Semgrep), les secrets (Gitleaks) et les dépendances vulnérables (Trivy).
- Produire un SBOM CycloneDX (Syft) et analyser les images Docker.
- Attester la provenance des artefacts et la vérifier.
- Bloquer la livraison quand un contrôle échoue, et le démontrer par des scénarios.

### 1.2 Répartition des responsabilités

**Tableau 1 : Organisation du groupe**

| Membre | Domaine | Principaux livrables |
|---|---|---|
| Hicham Ouaouche | Menaces, SAST, secrets | Modèle STRIDE, règles Semgrep et Gitleaks, portes SAST et secrets |
| Ait El Mahjoub Abdessamad | Pipeline, durcissement, provenance | Workflows, droits minimaux, attestation et vérification, CRUD |
| Ilyas Moussnaoui | Dépendances, SBOM, conteneurs | Trivy, matrice de priorisation, SBOM, Dockerfiles |

Dépôt du projet : https://github.com/hichamouaouche/ebank-devsecops. La sécurisation est passée par quinze pull requests fusionnées. L'état de départ est conservé sous l'étiquette `baseline`, ce qui permet de comparer avant et après.

## 2. Architecture de l'application

E-Bank permet à un client de demander un crédit, à un conseiller de le traiter et, pour un gros montant, à un analyste de le valider une seconde fois. Une notification et un journal d'audit sont produits à partir d'événements Kafka.

```mermaid
flowchart LR
    subgraph Clients
        NG["Angular :4200"]
        TG["Telegram"]
    end

    KC[("Keycloak :8180<br/>realm ebank<br/>OIDC + PKCE")]
    GW["API Gateway :9999<br/>valide le JWT, filtre /mcp"]
    EU["Eureka :8761"]

    subgraph Services
        CR["credit-service :8060<br/>(Postgres credit_db)"]
        NO["notification-service :8061<br/>(Postgres notification_db)"]
        AU["audit-service :8062<br/>(Postgres audit_db)"]
        CU["customer-service :8056"]
        EB["ebank-service :8057"]
    end

    BOT["ebank-bot :8058<br/>agent IA (Spring AI)"]
    K{{"Kafka :9092<br/>credit.created, credit.advised<br/>credit.decided, customer.approved"}}

    NG -- "1. login (code + PKCE)" --> KC
    NG -- "2. API + Bearer JWT" --> GW
    GW -- "routes via Eureka" --> CR
    GW --> NO
    GW --> AU
    GW --> CU
    GW --> EB
    GW --> BOT

    TG --> BOT
    BOT -- "outils MCP telegram_*<br/>(apres confirmation explicite)" --> CR
    BOT -. "client_credentials<br/>(role BOT)" .-> KC

    CR -- "evenements (cle = reference)" --> K
    K -- "credit.decided" --> NO
    K -- "credit.created, advised, decided" --> AU
    CU -- "customer.approved" --> K
    K -- "customer.approved" --> EB

    CR -. "verifie le JWT (JWK)" .-> KC
    NO -.-> KC
    AU -.-> KC
    GW -.-> KC
    CR --> EU
    NO --> EU
    AU --> EU
    GW --> EU
```

Les deux parcours de dépôt aboutissent au **même** `credit-service` :

| Parcours | Chemin | Identité du client |
|---|---|---|
| Angular | Angular → Gateway → `POST /credits` | JWT Keycloak (claim `sub`) |
| Telegram | Telegram → ebank-bot → outil MCP → `credit-service` | compte Telegram associé à l'identité Keycloak (voir A.7) |

> Le parcours Telegram est détaillé en A.7. Le client est toujours retrouvé par l'association Telegram ↔ identité Keycloak enregistrée
> en base : le bot et le LLM ne transmettent jamais d'identifiant de client.

**Tableau 2 : Composants de l'application**

| Composant | Rôle |
|---|---|
| **Keycloak** | Authentification (OpenID Connect, Authorization Code + PKCE), rôles `CLIENT` / `CONSEILLER` / `ANALYSTE` / `ADMIN`, inscription en ligne, et compte de service `ebank-bot` (rôle `BOT`) pour l'appel MCP. |
| **Gateway** | Point d'entrée unique, rejette toute requête sans JWT valide, réserve clients/comptes aux conseillers et la validation des dossiers à l'administrateur, **bloque `/mcp`**. |
| **credit-service** | Demandes de crédit, base propre, API REST, publication des événements Kafka, association Telegram et **outils MCP** (`/mcp`, réservé au rôle `BOT`). |
| **ebank-bot** | Chatbot : conversation Telegram de dépôt (machine à états, appelle l'outil MCP après confirmation) et assistant IA pour les conseillers. |
| **notification-service** | Consomme `credit.decided`, crée une notification par événement (idempotent). |
| **audit-service** *(extension)* | Consommateur Kafka indépendant : historique des dépôts et décisions, consultable par référence. |
| **customer-service** | Clients et dossiers d'ouverture de compte (pièce d'identité, décision de l'agent conformité). |
| **ebank-service** | Comptes bancaires ; ouvre le compte courant d'un client accepté. |
| **Kafka** | Bus d'événements : `credit.created`, `credit.advised`, `credit.decided`, `customer.approved`. |
| **angular-front** | Interface web des clients, conseillers, analystes et administrateurs (Angular 22, servie par Nginx). |
| **discovery-service** | Annuaire des services (Eureka). |

### 2.1 Exigences minimales de l'application

**Tableau 3 : Conformité de l'application**

| Exigence | Réponse |
|---|---|
| API REST avec opérations CRUD | `/customers` : création, lecture, modification et suppression, avec validation des champs et rôle exigé |
| Base de données | PostgreSQL 16, une base par service |
| Au moins trois tests automatisés | 50 tests Java et 9 tests Angular |
| Gestion des dépendances | Maven et npm |
| Dockerfile et documentation | `docker/`, `README.md` et dossier `docs/` |

La pile complète a été lancée avec les images durcies (Java 21, Spring Boot 4.1.4, Keycloak 26.0, Kafka 3.9.0, PostgreSQL 16). Le script `scripts/test-scenarios.sh` exécute 23 vérifications de bout en bout (authentification, isolation entre clients, décision, notification, audit) : **23 réussies, 0 échec**. Le chatbot n'a pas été lancé dans cet essai, car il demande une clé d'un fournisseur de modèle de langage.

Cet essai a révélé un défaut au premier démarrage : `audit-service` s'abonnait avant que les topics Kafka aient trois partitions et ne lisait que la première pendant plusieurs minutes (22 vérifications sur 23). La correction (`KAFKA_NUM_PARTITIONS: 3`) a été vérifiée sur des volumes neufs.

![Page de connexion (OpenID Connect avec Keycloak)](docs/images/23-application-connexion.jpg)

<p align="center"><em>Figure 1 : Page de connexion (OpenID Connect avec Keycloak)</em></p>

![Espace client après le traitement d'une demande de crédit](docs/images/24-application-espace-client.jpg)

<p align="center"><em>Figure 2 : Espace client après le traitement d'une demande de crédit</em></p>

## 3. Architecture du pipeline

![Enchaînement des jobs du pipeline](docs/images/pipeline.png)

<p align="center"><em>Figure 3 : Enchaînement des jobs du pipeline</em></p>

Deux workflows existent. `ci.yml` compile, teste, construit les images, atteste et publie. `security.yml` regroupe les analyses ; il est appelé par `ci.yml` à chaque push et s'exécute seul sur les pull requests.

**Tableau 4 : Séparation des événements de confiance**

| Événement | Jobs exécutés | Écriture autorisée |
|---|---|---|
| Pull request vers `main` | tests, analyses, construction et scan des images | aucune |
| Push sur `lab/**` | tests, analyses, images | aucune |
| Push sur `main` | tout, puis attestation, vérification et publication | attestation et registre, dans des jobs séparés |

### 3.1 Durcissement

**Tableau 5 : Mesures de durcissement**

| Mesure | Mise en œuvre | Menace traitée |
|---|---|---|
| Moindre privilège | `permissions: contents: read` pour tout le workflow | M3, M7 |
| Droits du jeton isolés | `packages: write` pour la publication ; `id-token` et `attestations: write` pour l'attestation | M3 |
| Actions tierces | fixées par le SHA du commit, avec la version en commentaire | M4 |
| Outils téléchargés | Trivy et Syft vérifiés par une empreinte écrite dans le dépôt ; Gitleaks par le fichier d'empreintes de l'éditeur | M4, M5 |
| Pull requests | événement `pull_request`, jamais `pull_request_target` | M7, M12 |
| Secrets | aucun secret enregistré ; `.env` généré à la volée ; publication avec `GITHUB_TOKEN` | M6 |
| Intégrité des artefacts | l'image publiée est celle qui a été analysée (`docker save` puis `docker load`) | M8 |
| Blocage avant publication | dépendances entre jobs (`needs`) | M5, M6, M11 |

Trivy demande une attention particulière : sa chaîne de publication a été compromise en mars 2026 (avis GHSA-69fq-xp46-6x23). La version 0.77.0 utilisée est postérieure à l'incident et son empreinte SHA-256 est contrôlée avant exécution.

### 3.2 Protection de la branche main

La branche `main` est protégée depuis le 28 décembre 2026. La règle s'applique aussi au propriétaire du dépôt. Les tests Java et Angular et le scan des images, exécutés par `ci.yml`, ne sont pas des contrôles obligatoires : leur échec n'empêche pas la fusion, mais il bloque la publication.

**Tableau 6 : Règle de protection de main**

| Réglage | Valeur |
|---|---|
| Pull request obligatoire avant fusion | oui |
| Contrôles obligatoires | `SAST (Semgrep)`, `Secrets (Gitleaks)`, `Dépendances et SBOM (Trivy, Syft)` |
| Approbation obligatoire | non : la relecture reste une règle d'équipe |
| Contournement par un administrateur | interdit |
| Réécriture et suppression de `main` | interdites |

![Pull request et contrôles rendus obligatoires](docs/images/33-protection-main-pr.jpg)

<p align="center"><em>Figure 4 : Pull request et contrôles rendus obligatoires</em></p>

![Les trois contrôles exigés avant toute fusion](docs/images/34-protection-main-controles.jpg)

<p align="center"><em>Figure 5 : Les trois contrôles exigés avant toute fusion</em></p>

![Pull request #14 : fusion impossible tant que les contrôles ne sont pas terminés](docs/images/35-pr14-fusion-bloquee.jpg)

<p align="center"><em>Figure 6 : Pull request #14 : fusion impossible tant que les contrôles ne sont pas terminés</em></p>

![Exécution complète du pipeline durci sur main (run 52277516557)](docs/images/16-pipeline-durci-provenance-verte.jpg)

<p align="center"><em>Figure 7 : Exécution complète du pipeline durci sur main (run 52277516557)</em></p>

## 4. Modélisation des menaces

La méthode STRIDE a été appliquée à tout ce qui transforme le code en images publiées, à l'état initial du dépôt.

### 4.1 Actifs sensibles

**Tableau 7 : Actifs**

| Id | Actif | Propriété à protéger |
|---|---|---|
| A1 | Code source et historique Git | intégrité |
| A2 | Workflows GitHub Actions | intégrité |
| A3 | Jeton `GITHUB_TOKEN` | confidentialité |
| A4 | Clés des fournisseurs (modèle de langage, Telegram, Discord) | confidentialité |
| A5 | Secrets de démonstration (Keycloak, base) | confidentialité |
| A6 | Dépendances et images de base | intégrité |
| A7 | Jar et images publiés | intégrité et provenance |

### 4.2 Frontières de confiance

**Tableau 8 : Frontières de confiance**

| Frontière | Passage | Risque principal |
|---|---|---|
| F1 | Poste du développeur vers GitHub | compte compromis, secret poussé |
| F2 | Pull request vers `main` | code ou workflow malveillant accepté |
| F3 | Sources tierces vers le runner | dépendance, action ou image piégée |
| F4 | Runner vers le registre | publication d'un artefact non contrôlé |
| F5 | Registre vers l'exécution | substitution d'une image |

### 4.3 Matrice des menaces et traitement

Vraisemblance (V) et impact (I) sont notés de 1 à 3 ; le risque est leur produit.

**Tableau 9 : Menaces STRIDE**

| Id | STRIDE | Menace | V×I | Traitement réalisé |
|---|---|---|---|---|
| M1 | Spoofing | Commit avec un compte volé ou un auteur usurpé | 6 | pull request obligatoire sur `main` ; 2FA recommandée |
| M2 | Tampering | Modification non autorisée du code | 6 | tests et analyses bloquants ; `main` protégée |
| M3 | Tampering | Modification du pipeline pour voler le jeton | 6 | droits minimaux, pas de `pull_request_target` |
| M4 | Tampering | Étiquette d'une action déplacée | 6 | actions fixées par SHA |
| M5 | Tampering | Dépendance ou image vulnérable | 9 | Trivy, SBOM, mises à jour, portes |
| M6 | Information disclosure | Secret dans le dépôt ou l'historique | 9 | Gitleaks bloquant, secrets hors Git |
| M7 | Information disclosure | Secret du pipeline exposé à une PR | 3 | aucun secret sur les pull requests |
| M8 | Tampering | Substitution d'un artefact | 6 | attestation vérifiée |
| M9 | Repudiation | Origine d'un artefact impossible à prouver | 6 | provenance signée des jar ; images non attestées |
| M10 | Elevation of privilege | Conteneur en root | 4 | utilisateurs non privilégiés, contrôle des Dockerfiles |
| M11 | Elevation of privilege | Défaut de code exploitable | 6 | Semgrep, tests des droits |
| M12 | Denial of service | Pipeline saturé par des contributions externes | 2 | annulation des exécutions inutiles ; validation des nouveaux contributeurs |

## 5. Méthodologie

- **Mesurer l'état initial** : l'étiquette `baseline` est analysée avant toute correction.
- **Analyser** chaque résultat : vrai positif, faux positif ou risque accepté.
- **Corriger** dans une branche, puis fusionner par pull request après une CI verte.
- **Automatiser** le contrôle et définir ce qui bloque.
- **Prouver le blocage** sur des branches `lab/**` avec des défauts volontaires et des secrets fictifs. Ces branches ne sont jamais fusionnées et ne publient rien.
- **Retester** après chaque correction.

**Tableau 10 : Outils**

| Outil | Version | Usage | Rapport produit |
|---|---|---|---|
| Semgrep | 1.190.0 | analyse statique du code | JSON et SARIF |
| Gitleaks | 8.30.1 | secrets dans l'historique | JSON (valeurs masquées) |
| Trivy | 0.77.0 | dépendances, images, Dockerfiles | JSON et `matrice.csv` |
| Syft | 1.58.0 | SBOM | CycloneDX 1.7 |
| GitHub Artifact Attestations | v4.2.2 | provenance | attestation signée |

Les numéros « run » cités dans ce rapport sont les exécutions GitHub Actions consultables à l'adresse `https://github.com/hichamouaouche/ebank-devsecops/actions/runs/<numéro>`.

### 5.1 Reproduire les résultats sur son poste

Le script `scripts/analyser.sh` installe les outils aux versions de la CI et rejoue Semgrep, Gitleaks, la construction des jar, les SBOM, Trivy et les portes. L'option `--images` ajoute la construction et l'analyse des images. Il a été exécuté sans cette option le 28 décembre 2026 : toutes les portes sont ouvertes, sans résultat Semgrep, secret ni vulnérabilité, comme dans la CI.

```bash
scripts/analyser.sh            # code, secrets, dépendances, SBOM, Dockerfiles
scripts/analyser.sh --images   # les images en plus
```

## 6. Résultats SAST

### 6.1 Configuration

Semgrep s'exécute avec les règles `p/default`, `p/java`, `p/typescript`, `p/dockerfile`, `p/docker-compose`, `p/github-actions` et les règles du projet `.semgrep/ebank.yml`.

### 6.2 État initial

Avec les seules règles génériques, Semgrep signale 14 avertissements (run 52203371522) et aucun défaut grave. Ces règles ne voient ni le CORS ouvert ni les routes sans authentification.

![Semgrep avec les règles génériques : 14 avertissements](docs/images/01-etat-initial-semgrep.jpg)

<p align="center"><em>Figure 8 : Semgrep avec les règles génériques : 14 avertissements</em></p>

Après l'ajout des règles du projet (run 52203867348), 18 résultats apparaissent, dont 4 erreurs.

![Semgrep avec les règles du projet : 4 erreurs](docs/images/04-avant-correction-semgrep-4-erreurs.jpg)

<p align="center"><em>Figure 9 : Semgrep avec les règles du projet : 4 erreurs</em></p>

**Tableau 11 : Analyse des quatre erreurs**

| Constat (ERROR) | Fichier | Impact | Correction |
|---|---|---|---|
| CORS ouvert à toutes les origines | `gateway-service/…/application.yml` | un site tiers peut appeler l'API depuis le navigateur d'un utilisateur | origine limitée à `http://localhost:4200` |
| Mémoire de conversation partagée | `EbankAIAgent.java` | un utilisateur peut obtenir des données d'un autre | une mémoire par utilisateur |
| Routes du bot sans authentification | `BotSecurityConfig.java` | assistant utilisable sans rôle | rôle `CONSEILLER` exigé, test 401, 403 et 200 |
| Routes clients sans authentification | `customer-service/…/SecurityConfig.java` | routes internes exposées | exception documentée (risque résiduel) |

### 6.3 Faux positifs

Quatre alertes `urllib` dynamique de `scripts/test-telegram.py` et deux de `scripts/ci/vulns.py` sont des faux positifs : l'hôte est une constante et seuls des numéros CVE sont envoyés. Elles sont marquées `nosemgrep` sur les lignes concernées, avec la justification.

### 6.4 Après correction

Le nombre d'erreurs passe à 0. Les 10 avertissements restants concernaient les actions désignées par une étiquette ; ils ont disparu avec le durcissement du pipeline. Résultat final : **0 résultat** (run 52280229378). Une première correction laissait une erreur à cause d'un commentaire `nosemgrep` mal placé : seule la lecture du rapport, et non la couleur verte du job, l'a montré.

![Après correction : plus aucune erreur Semgrep](docs/images/07-apres-correction-semgrep-0-erreur.jpg)

<p align="center"><em>Figure 10 : Après correction : plus aucune erreur Semgrep</em></p>

## 7. Résultats de détection des secrets

### 7.1 État initial

Les règles par défaut de Gitleaks ne trouvent **aucun** secret alors que des mots de passe de démonstration sont versionnés : ils sont courts et peu aléatoires. Deux règles propres au projet ont été ajoutées dans `.gitleaks.toml`. Elles signalent alors **23 résultats**.

![Liste des 23 résultats Gitleaks (les valeurs ne sont jamais affichées)](docs/images/06-avant-correction-gitleaks-liste.jpg)

<p align="center"><em>Figure 11 : Liste des 23 résultats Gitleaks (les valeurs ne sont jamais affichées)</em></p>

### 7.2 Analyse

**Tableau 12 : Analyse des résultats**

| Résultat | Nature | Traitement |
|---|---|---|
| 8 mots de passe de comptes de démonstration (realm) | données fictives publiées dans le README | exception sur les valeurs exactes, dans le realm seulement |
| Secrets dans les configurations (base, Keycloak, comptes de service) | vrais positifs | remplacés par des variables d'environnement |
| Libellés « Mot de passe » du thème | faux positifs | exception limitée au dossier des messages |
| `${VARIABLE:?lancer …}` et `os.environ[…]` | faux positifs de syntaxe | exception sur le motif exact |
| Anciennes valeurs du commit d'import | restent dans l'historique | neutralisées, empreintes dans `.gitleaksignore` |

![Après correction : 0 secret](docs/images/08-apres-correction-gitleaks-0.jpg)

<p align="center"><em>Figure 12 : Après correction : 0 secret</em></p>

### 7.3 Solution de gestion des secrets

`./scripts/init-env.sh` génère des valeurs aléatoires dans un fichier `.env` ignoré par Git. Les services, Docker Compose et l'import du realm Keycloak lisent ces variables. En CI, le fichier est généré pendant l'exécution. En production, un coffre (HashiCorp Vault ou équivalent) fournirait les valeurs.

Les nouvelles occurrences sont vérifiées à chaque push et sur chaque pull request, sur tout l'historique de la branche.

## 8. Analyse des dépendances

### 8.1 Méthode

Les jar construits sont analysés (dépendances directes et transitives), ainsi que les dépendances npm. Le script `vulns.py` ajoute pour chaque CVE la liste des failles exploitées (CISA KEV) et la probabilité d'exploitation (EPSS de FIRST), puis classe et applique la porte.

### 8.2 État initial

**46 vulnérabilités** (paquet, version, CVE) : 15 CRITICAL, 17 HIGH, 13 MEDIUM et 1 LOW, correspondant à **34 CVE distinctes**. Elles sont toutes dans des dépendances Maven **transitives** ; aucune n'était dans KEV (run 52272311758).

![Trivy sur l'état initial](docs/images/17-baseline-trivy-46-vulns.jpg)

<p align="center"><em>Figure 13 : Trivy sur l'état initial</em></p>

### 8.3 Matrice de priorisation

Règle automatique : **P1** si KEV, ou EPSS ≥ 0,10, ou CRITICAL avec correctif ; **P2** si CRITICAL sans correctif ou HIGH avec correctif ; **P3** sinon. Le tableau suivant détaille un échantillon : exposition, usage effectif et impact analysés à la main à partir des arbres Maven, du code et de la configuration.

**Tableau 13 : Priorisation d'un échantillon**

| CVE et paquet | CVSS / EPSS / KEV | Présence | Exposition | Utilisation effective | Impact | Pri. |
|---|---|---|---|---|---|---|
| CVE-2026-65637 tomcat-embed-core | 9,8 / 0,013 / non | 7 services | passerelle | serveur utilisé, sans TLS : condition absente | faible ici | P1 |
| CVE-2026-59414 spring-boot-security | 9,1 / 0,008 / non | 6 services | passerelle | classes visées absentes du code | faible ici | P1 |
| CVE-2026-111108 kafka-clients | 9,1 / 0,006 / non | 5 services | interne | clients seulement : il faudrait un broker hostile | faible ici | P1 |
| CVE-2026-84939 freemarker | 9,1 / 0,007 / non | discovery | port 8761, hors passerelle | oui, pages Eureka | moyen | P1 |
| CVE-2026-89407 jackson-core | 7,5 / 0,008 / non | 8 services | passerelle | oui, lecture du JSON | moyen | P2 |
| CVE-2026-93452 snappy-java | 7,5 / 0,006 / non | 5 services | interne | non : aucune compression configurée | faible | P2 |
| CVE-2021-44228 log4j-core (labo) | 10 / 1,000 / oui | customer | passerelle | non importé par le code (SLF4J, Logback) | fort si utilisé | P1 |

Trois notions sont distinguées. La **présence** : la bibliothèque est dans le jar. L'**exposition** : un attaquant peut l'atteindre. L'**exploitabilité** : les conditions précises de la faille sont réunies. La priorité automatique ne tient pas compte de ces conditions, étudiées ci-après. L'absence d'usage constaté réduit le risque mais ne dispense pas de corriger.

### 8.4 Conditions d'exploitation des 34 CVE

Pour chaque CVE, la condition décrite par l'avis a été comparée au code et à la configuration. **27** ont des conditions non réunies, **2** des conditions plausibles (`jackson-core` par les champs numériques des requêtes, `snappy-java` si un attaquant publie sur le broker, qui n'a pas d'authentification), **4** supposent qu'un serveur contacté (service interne ou broker) soit hostile et **1** reste à vérifier (`freemarker`).

Cette lecture porte sur le code de l'application, pas sur l'usage interne de chaque bibliothèque, et aucune faille n'a été reproduite. Elle ne dispense pas de corriger : toutes l'ont été.

**Tableau 14 : Conditions d'exploitation**

| CVE | Composant | Condition d'exploitation | Dans ce projet | Conditions |
|---|---|---|---|---|
| CVE-2026-65637 | `tomcat` | HTTP/2 avec contrôle SNI strict (TLS) | aucun TLS sur les services | non réunies |
| CVE-2026-65182 | `tomcat` | contraintes de sécurité servlet dans un ordre précis | aucune : l'accès est géré par Spring Security | non réunies |
| CVE-2026-65905 | `tomcat` | authentification DIGEST | non utilisée (jetons OAuth2) | non réunies |
| CVE-2026-68525 | `tomcat` | authentification FORM | non utilisée | non réunies |
| CVE-2026-118028 | `tomcat` | règles de `RewriteValve` | aucune | non réunies |
| CVE-2026-59414 | `spring-boot-security` | `EndpointRequest` ou `PathRequest` | absents du code | non réunies |
| CVE-2026-59273 | `spring-security-web` | données non fiables liées à un `ELRequestMatcher` | classe non utilisée | non réunies |
| CVE-2026-110985 | `kafka-clients` | broker en SASL/OAUTHBEARER sans JWKS | connexion `PLAINTEXT`, pas de SASL | non réunies |
| CVE-2026-111108 | `kafka-clients` | lecture d'un message Kafka (l'avis vise le broker, le code est dans tous les lecteurs) | les services lisent les réponses du broker, sans TLS | serveur appelé hostile |
| CVE-2026-111115 | `kafka-clients` | lecture d'un message Kafka (l'avis vise le broker, le code est dans tous les lecteurs) | les services lisent les réponses du broker, sans TLS | serveur appelé hostile |
| CVE-2026-71290 | `httpclient5` | client HTTP asynchrone | aucun client asynchrone dans le code | non réunies |
| CVE-2026-64607 | `httpclient5` | en-tête `Content-Encoding` invalide dans une réponse | seuls des services internes sont appelés | serveur appelé hostile |
| CVE-2026-54399 | `httpcore5` | en-têtes excessifs envoyés par le pair | utilisé côté client vers des services internes | serveur appelé hostile |
| CVE-2026-54428 | `httpcore5-h2` | échange HTTP/2 | HTTP/2 non configuré | non réunies |
| CVE-2020-13956 | `httpclient` | URI mal formée venant d'une entrée non fiable | adresses issues de la configuration | non réunies |
| CVE-2026-89407 | `jackson-core` | nombre transmis sous forme de texte très long | les requêtes ont des champs numériques (montant d'un crédit) | plausibles |
| CVE-2026-89425 | `jackson-core` | analyseur créé à partir d'un `DataInput` | non utilisé par le code | non réunies |
| CVE-2026-68497 | `jackson-databind` | champ `Duration` ou `XMLGregorianCalendar` | aucun champ de ce type | non réunies |
| CVE-2026-19032 | `jackson-databind` | champ `java.nio.file.Path` | aucun champ de ce type | non réunies |
| CVE-2026-83557 | `jackson-databind` | `@JsonTypeInfo` sur un type très général | aucune annotation | non réunies |
| CVE-2026-91776 | `jackson-databind` | `@JsonTypeInfo` avec `defaultImpl` | aucune annotation | non réunies |
| CVE-2026-91777 | `jackson-databind` | `@JsonIdentityInfo` | aucune annotation | non réunies |
| CVE-2026-108106 | `snappy-java` | décompression d'un message forgé | un consommateur Kafka décompresse ce qu'il reçoit ; broker sans authentification | plausibles |
| CVE-2026-116590 | `snappy-java` | appel à `arrayCopy` ou `rawRead` avec des bornes fournies | non appelés par le code | non réunies |
| CVE-2026-93451 | `snappy-java` | méthodes typées `uncompress*Array` | non appelées par le code | non réunies |
| CVE-2026-93452 | `snappy-java` | compression vers un tampon trop petit | aucune compression configurée | non réunies |
| CVE-2026-106449 | `lz4-java` | `LZ4BlockInputStream` avec une option non standard | classe non utilisée par le code | non réunies |
| CVE-2026-106450 | `lz4-java` | lecture par `LZ4FrameInputStream` | classe non utilisée par le code | non réunies |
| CVE-2026-106451 | `lz4-java` | autre utilisateur local sur le même dossier temporaire | un seul utilisateur dans le conteneur | non réunies |
| CVE-2026-106452 | `lz4-java` | lecture par `LZ4BlockInputStream` | classe non utilisée par le code | non réunies |
| CVE-2026-106453 | `lz4-java` | `LZ4DecompressorWithLength` | classe non utilisée par le code | non réunies |
| CVE-2026-59949 | `lz4-java` | arguments invalides passés à XXHash | non appelé par le code | non réunies |
| CVE-2026-84939 | `freemarker` | identifiant de langue mal formé choisi par l'attaquant | tableau de bord Eureka, port 8761 | non vérifiées |
| CVE-2026-102554 | `guava` | désérialisation Java de collections Guava | aucune désérialisation Java dans le code | non réunies |

### 8.5 Mise à jour et nouveau test

- Spring Boot 4.1.4 pour les huit services.
- Versions forcées pour snappy-java, lz4-java et Guava.
- HttpClient 4.5.14 à la place de la version 4.5.3 tirée par `eureka-client` (CVE-2020-13956), dernière faille restante.

Après mise à jour, les huit services passent leurs tests et Trivy trouve **0 vulnérabilité** (run 52280229378). « Zéro » signifie : aucune faille connue de la base de Trivy le jour de l'analyse.

## 9. Analyse des images Docker

### 9.1 Vulnérabilités avant et après

**Tableau 15 : Comparaison (run 52272311758 puis 52283730709)**

| Image | Avant | Après |
|---|---|---|
| Images Java, paquets système (chacune) | 19 HIGH, 22 MEDIUM, 13 LOW | 0 |
| Images Java, bibliothèques (CRITICAL) | 1 à 10 selon le service | 0 |
| Front, paquets système | 3 CRITICAL, 77 HIGH, 109 MEDIUM, 49 LOW | 0 |
| Défaut de Dockerfile HIGH | 1 (front en root) | 0 |

Les failles des **paquets système** viennent de l'image de base et se corrigent en changeant de base ou par `apk upgrade`. Les failles **applicatives** viennent des bibliothèques du jar et se corrigent dans les `pom.xml`.

### 9.2 Durcissement des Dockerfiles

Avant, image du front :

```dockerfile
FROM nginx:1.27-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist/angular-front/browser /usr/share/nginx/html
```

Après :

```dockerfile
FROM nginxinc/nginx-unprivileged:1.31-alpine@sha256:b5047b9b…
USER root
RUN apk upgrade --no-cache
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist/angular-front/browser /usr/share/nginx/html
USER 101
HEALTHCHECK --interval=30s --timeout=3s CMD wget -q --spider http://127.0.0.1:4200/ || exit 1
```

**Tableau 16 : Bonnes pratiques appliquées**

| Pratique | Services Java | Front |
|---|---|---|
| Base fixée par empreinte | `eclipse-temurin:21-jre-alpine-3.24@sha256:…` | `nginx-unprivileged:1.31-alpine@sha256:…` |
| Image minimale | JRE seul | Node seulement à la construction (multi-étapes) |
| Utilisateur non privilégié | `app` | `101` |
| Code non modifiable par le service | jar propriété de root | fichiers propriété de root |
| Contrôle de santé | non (défaut LOW accepté) | oui |

Les conteneurs lancés pendant l'essai de bout en bout tournaient bien avec l'utilisateur `app` pour les services et `101` pour le front.

## 10. SBOM CycloneDX

Un SBOM est l'inventaire des composants d'un artefact. Syft en génère un par service et un pour le front, au format CycloneDX 1.7, à chaque exécution. Ils sont archivés dans l'artefact `sbom-cyclonedx` puis analysés par `trivy sbom`.

**Tableau 17 : Contenu des SBOM (run 52283730709)**

| Artefact | Composants | Dépendances Maven directes |
|---|---|---|
| audit-service | 144 | 8 |
| credit-service | 167 | 9 |
| customer-service | 180 | 14 |
| discovery-service | 125 | 2 |
| ebank-bot | 214 | 12 |
| ebank-service | 195 | 14 |
| gateway-service | 139 | 4 |
| notification-service | 144 | 8 |
| front | 49 | sans objet |

![SBOM CycloneDX générés par le pipeline (run 52283730709)](docs/images/30-sbom-cyclonedx.jpg)

<p align="center"><em>Figure 14 : SBOM CycloneDX générés par le pipeline (run 52283730709)</em></p>

![Rapports et SBOM archivés par le pipeline](docs/images/31-rapports-archives.jpg)

<p align="center"><em>Figure 15 : Rapports et SBOM archivés par le pipeline</em></p>

La comparaison entre composants et dépendances directes montre que la grande majorité du code embarqué est **transitif** : quelques lignes dans un `pom.xml` apportent plus d'une centaine de bibliothèques.

**Tableau 18 : SBOM, rapport et attestation**

| Document | Question à laquelle il répond | Limite |
|---|---|---|
| SBOM | De quoi l'artefact est-il composé ? | ne dit pas ce qui est vulnérable |
| Rapport de vulnérabilités | Quels composants ont une faille connue aujourd'hui ? | change avec la base de vulnérabilités |
| Attestation de provenance | Qui a construit l'artefact, depuis quel dépôt et quel commit ? | ne dit pas que le code est sûr |

## 11. Provenance et vérification des artefacts

Sur `main`, le job `provenance` signe une attestation (`actions/attest-build-provenance`) pour les huit jar. Le job `verification` les contrôle avec la CLI GitHub. La même vérification peut être faite sur un poste :

```bash
gh run download <id> --pattern 'jar-*' --dir dist
gh attestation verify dist/jar-credit-service/credit-service-0.0.1-SNAPSHOT.jar \
  --repo hichamouaouche/ebank-devsecops \
  --signer-workflow hichamouaouche/ebank-devsecops/.github/workflows/ci.yml
```

**Tableau 19 : Identité attestée**

| Élément identifié | Valeur constatée (run 52283730709) |
|---|---|
| Dépôt | https://github.com/hichamouaouche/ebank-devsecops |
| Workflow signataire | `.github/workflows/ci.yml@refs/heads/main` |
| Commit source | `5663369576e510ab507d5b905ebbdf38e2e4a068` |
| Identité de construction | `https://token.actions.githubusercontent.com`, runner hébergé par GitHub |

Une copie d'un jar modifiée d'un seul octet est refusée : son empreinte change et aucune attestation n'existe pour elle (réponse HTTP 404).

![Provenance vérifiée et jar modifié refusé](docs/images/18-provenance-verifiee-jar-modifie-refuse.jpg)

<p align="center"><em>Figure 16 : Provenance vérifiée et jar modifié refusé</em></p>

### 11.1 Sigstore, Cosign et SLSA

- **Sigstore** : signature sans clé à conserver. Le workflow prouve son identité par un jeton OIDC, l'autorité Fulcio délivre un certificat de courte durée et le journal public Rekor enregistre la signature. Les attestations d'un dépôt public s'appuient sur ce service.
- **Cosign** : outil en ligne de commande de Sigstore pour signer et vérifier des images et des fichiers. Il n'est pas utilisé ici ; il serait le complément naturel pour signer les images du registre.
- **SLSA** : cadre de niveaux d'exigences sur la construction. Une provenance signée produite par un service de build hébergé correspond au niveau Build L2 ; le niveau L3 demande en plus d'isoler la construction, par exemple dans un workflow réutilisable.

## 12. Politique de sécurité du pipeline

**Tableau 20 : Portes de sécurité**

| Porte | Outil | Bloque quand | Non bloquant |
|---|---|---|---|
| SAST | Semgrep | un résultat ERROR, HIGH ou CRITICAL | WARNING et INFO, affichés |
| Secrets | Gitleaks | un secret hors exception documentée | aucun |
| Dépendances | Trivy | faille CRITICAL ou dans KEV, avec correctif ; liste KEV indisponible | le reste, classé dans la matrice |
| Images | Trivy | même règle sur système et bibliothèques | idem |
| Dockerfiles | Trivy config | défaut HIGH ou CRITICAL | LOW (contrôle de santé des services) |

- Un rapport absent ou illisible fait échouer la porte ; les rapports sont archivés avant l'évaluation.
- Une faille sans correctif ne bloque pas, mais reste visible.
- Sur `main`, la publication attend toutes les portes et la vérification de la provenance.

### 12.1 Procédure en cas de blocage

- Lire l'annotation du job (règle, fichier, ligne ou CVE), corriger, puis pousser.
- Secret : le **révoquer** d'abord, car le supprimer du dernier commit ne suffit pas. Faux positif : ajouter une exception.

### 12.2 Exceptions

Une exception est justifiée par écrit, limitée à l'occurrence et relue en pull request.

**Tableau 21 : Exceptions en vigueur**

| Exception | Portée | Justification |
|---|---|---|
| Routes `permitAll` de `customer-service` | une ligne | routes internes appelées sans jeton ; risque résiduel |
| Appels `urllib` (deux scripts) | six lignes | hôtes constants |
| Comptes de démonstration | valeurs exactes, realm seulement | données fictives |
| Lectures de variables, libellés traduits | motifs exacts, un dossier | aucune valeur secrète |
| Anciens secrets du commit d'import | empreintes exactes | valeurs plus acceptées par l'application |

### 12.3 Artefacts de sécurité

Chaque exécution archive ses rapports : ils se téléchargent depuis la page du run (par exemple [52283730709](https://github.com/hichamouaouche/ebank-devsecops/actions/runs/52283730709)). GitHub les supprime après un délai, court pour les jar (3 jours).

**Tableau 22 : Artefacts de sécurité**

| Artefact | Contenu |
|---|---|
| `rapport-semgrep` | analyse statique (JSON et SARIF) |
| `rapport-gitleaks` | détection des secrets, valeurs masquées |
| `rapport-dependances` | vulnérabilités des dépendances, matrice, Dockerfiles |
| `rapport-image-<service>` | vulnérabilités de chaque image |
| `sbom-cyclonedx` | les neuf SBOM CycloneDX |
| `jar-<service>` | fichiers jar attestés |

## 13. Scénarios de sécurité

Six scénarios ont été exécutés. Les défauts sont volontaires, placés sur des branches de laboratoire ; les secrets sont fictifs.

**Tableau 23 : Synthèse des scénarios**

| N° | Scénario | Porte | Échec | Succès après correction |
|---|---|---|---|---|
| 1 | Injection SQL et CORS ouvert | SAST | 52207629854 | 52208006398 |
| 2 | Secret écrit en clair | Secrets | 52207651703 | 52208318334 |
| 3 | Dépendance Log4j vulnérable | Dépendances | 52277610919 | 52278846173 |
| 4 | Dockerfile en root | Dockerfiles | 52277619087 | 52278858584 |
| 5 | Image de base vulnérable | Images | 52279304877 | 52282337261 |
| 6 | Artefact modifié | Provenance | copie refusée | original accepté (52283730709) |

![Exécutions en échec puis réussies des branches de laboratoire (le commit du run #31 dit « porte images » : il s'agit de la porte Dockerfiles)](docs/images/29-runs-laboratoire-et-main.jpg)

<p align="center"><em>Figure 17 : Exécutions en échec puis réussies des branches de laboratoire (le commit du run #31 dit « porte images » : il s'agit de la porte Dockerfiles)</em></p>

### 13.1 Défaut de code bloqué par la porte SAST

| Élément | Contenu |
|---|---|
| Risque étudié | Injection SQL (lecture ou modification de la base) et appels depuis n'importe quel site. |
| Outil et configuration | Semgrep, blocage sur la sévérité ERROR. |
| Procédure | Branche `lab/defaut-sast` : point d'entrée qui concatène la saisie dans la requête SQL ; CORS remis à `*`. |
| Résultat observé | Job en échec : `tainted-sql-string` et `ebank-cors-toutes-origines` en ERROR. |
| Impact | Un attaquant pourrait lire les données des autres clients. |
| Correction ou prévention | Requête paramétrée et origine limitée au front. |
| Nouveau test | Porte ouverte, 0 erreur (run 52208006398). |

![Scénario 1 : pipeline bloqué par la porte SAST](docs/images/09-porte-sast-bloque.jpg)

<p align="center"><em>Figure 18 : Scénario 1 : pipeline bloqué par la porte SAST</em></p>

![Scénario 1 : règles déclenchées](docs/images/10-porte-sast-bloque-detail.jpg)

<p align="center"><em>Figure 19 : Scénario 1 : règles déclenchées</em></p>

![Scénario 1 : après correction](docs/images/13-sast-corrige-vert.jpg)

<p align="center"><em>Figure 20 : Scénario 1 : après correction</em></p>

### 13.2 Secret bloqué par la porte secrets

| Élément | Contenu |
|---|---|
| Risque étudié | Un secret poussé dans Git est lisible par toute personne ayant accès au dépôt. |
| Outil et configuration | Gitleaks sur l'historique de la branche ; tout secret bloque. |
| Procédure | Branche `lab/secret-fictif` : ajout d'un secret fictif dans un fichier de configuration. |
| Résultat observé | Job en échec, règle `ebank-secret-en-clair`. Après une première correction (variable à la place de la valeur), la porte reste fermée : le secret est dans l'historique (run 52208012267). |
| Impact | Supprimer la ligne ne protège rien. |
| Correction ou prévention | Révoquer, lire la valeur d'une variable d'environnement et purger l'historique de la branche. |
| Nouveau test | Porte ouverte, 0 secret (run 52208318334). |

![Scénario 2 : secret détecté](docs/images/11-porte-secrets-bloque.jpg)

<p align="center"><em>Figure 21 : Scénario 2 : secret détecté</em></p>

![Scénario 2 : le secret reste dans l'historique](docs/images/12-secret-toujours-dans-historique.jpg)

<p align="center"><em>Figure 22 : Scénario 2 : le secret reste dans l'historique</em></p>

![Scénario 2 : après purge de l'historique](docs/images/14-secret-purge-vert.jpg)

<p align="center"><em>Figure 23 : Scénario 2 : après purge de l'historique</em></p>

### 13.3 Dépendance vulnérable bloquée

| Élément | Contenu |
|---|---|
| Risque étudié | Exécution de code à distance par une bibliothèque de journalisation (Log4Shell). |
| Outil et configuration | Trivy, porte dépendances (CRITICAL ou KEV avec correctif). |
| Procédure | Branche `lab/dependance-vulnerable` : ajout de `log4j-core` 2.14.1 à `customer-service`. |
| Résultat observé | Porte fermée sur CVE-2021-44228 et CVE-2021-45046 (KEV, EPSS 1,000). Aucune image construite ni publiée. |
| Impact | Prise de contrôle du service si la bibliothèque traitait une saisie d'utilisateur. |
| Correction ou prévention | Retrait de la dépendance ; en général, passage à la version corrigée. |
| Nouveau test | Pipeline vert (run 52278846173). |

![Scénario 3 : pipeline arrêté à la porte dépendances](docs/images/19-porte-dependances-bloque-log4j.jpg)

<p align="center"><em>Figure 24 : Scénario 3 : pipeline arrêté à la porte dépendances</em></p>

![Scénario 3 : CVE détectées et priorité](docs/images/20-porte-dependances-bloque-detail.jpg)

<p align="center"><em>Figure 25 : Scénario 3 : CVE détectées et priorité</em></p>

### 13.4 Dockerfile en root bloqué

| Élément | Contenu |
|---|---|
| Risque étudié | Une faille du serveur web donne les droits root dans le conteneur. |
| Outil et configuration | `trivy config`, blocage sur les défauts HIGH et CRITICAL. |
| Procédure | Branche `lab/defaut-docker` : retour à `nginx:1.27-alpine` sans utilisateur. |
| Résultat observé | Porte fermée sur DS-0002 ; les images ne sont pas construites. |
| Impact | Une compromission du serveur web est plus grave. |
| Correction ou prévention | Retour au Dockerfile durci. |
| Nouveau test | Pipeline vert (run 52278858584). |

![Scénario 4 : pipeline bloqué](docs/images/21-porte-dockerfile-bloque.jpg)

<p align="center"><em>Figure 26 : Scénario 4 : pipeline bloqué</em></p>

![Scénario 4 : défaut DS-0002](docs/images/22-porte-dockerfile-bloque-detail.jpg)

<p align="center"><em>Figure 27 : Scénario 4 : défaut DS-0002</em></p>

### 13.5 Image vulnérable bloquée

| Élément | Contenu |
|---|---|
| Risque étudié | Paquets système avec des failles exploitées activement. |
| Outil et configuration | `trivy image`, même règle que pour les dépendances. |
| Procédure | Branche `lab/image-vulnerable` : ancienne base Nginx sans correctifs mais avec `USER 101`, pour passer la porte Dockerfile. |
| Résultat observé | Porte Dockerfile ouverte, porte images fermée sur le front : `brotli-libs` (CVE-2026-111497) et `libxslt` (CVE-2026-125350) dans KEV, `libssl3` et `libcrypto3` CRITICAL. |
| Impact | Publication d'une image attaquable avec des exploits connus. |
| Correction ou prévention | Base récente fixée par empreinte et `apk upgrade`. |
| Nouveau test | Pipeline vert (run 52282337261). |

![Scénario 5 : seule l'image du front échoue](docs/images/25-porte-images-bloque.jpg)

<p align="center"><em>Figure 28 : Scénario 5 : seule l'image du front échoue</em></p>

![Scénario 5 : CVE bloquantes](docs/images/26-porte-images-bloque-detail.jpg)

<p align="center"><em>Figure 29 : Scénario 5 : CVE bloquantes</em></p>

### 13.6 Artefact modifié après sa construction

| Élément | Contenu |
|---|---|
| Risque étudié | Un jar remplacé entre sa construction et son déploiement. |
| Outil et configuration | `gh attestation verify` avec contrôle du dépôt et du workflow signataire. |
| Procédure | Ajout d'un octet à une copie d'un jar vérifié. |
| Résultat observé | Original accepté, copie refusée (HTTP 404 : aucune attestation pour cette empreinte). |
| Impact | Déploiement d'un code que le pipeline n'a pas produit. |
| Correction ou prévention | Vérifier l'attestation avant tout déploiement. |
| Nouveau test | La vérification est rejouée à chaque push sur `main`. |

La capture de ce scénario est la figure de la section 11.

## 14. Corrections réalisées

**Tableau 24 : Pull requests fusionnées**

| PR | Correction | Domaine |
|---|---|---|
| #1 | Première analyse Semgrep et Gitleaks de l'état initial | SAST, secrets |
| #2 | Modèle de menaces STRIDE et règles de détection du projet | menaces |
| #3 | Secrets hors du code, CORS restreint, assistant protégé | secrets, SAST |
| #4 | Portes de sécurité SAST et secrets | politique |
| #5 | Documentation de l'analyse du code et des secrets | documentation |
| #6 | Publication des images bloquée par les portes | pipeline |
| #7 | Modification et suppression des clients, protégées par rôle | application |
| #8 | Dépendances mises à jour et images durcies | SCA, Docker |
| #9 | Portes dépendances, images et Dockerfiles ; SBOM CycloneDX | SCA, SBOM |
| #10 | Actions fixées par SHA, droits minimaux, provenance | pipeline |
| #11 | Client introuvable en 404, tests d'accès, porte fermée sans KEV, HttpClient 4.5.14 | application, SCA |
| #12 | Partitions Kafka, nouvel essai de publication, documentation | fiabilité |
| #13 | Documentation : preuves du dernier run et droits de customer-service | documentation |
| #14 | Script de reproduction, conditions d'exploitation, protection de main | pipeline, SCA |
| #15 | Portée exacte des contrôles obligatoires, failles Kafka côté client | documentation |

Une porte s'est aussi révélée contournable au départ : les images étaient publiées même quand les analyses échouaient, parce que les deux workflows étaient indépendants. La PR #6 a fait appeler les analyses par le pipeline de publication.

Le run 52281035788 de `main` a échoué à la publication d'une image, le registre ayant coupé la connexion. Les portes n'étaient pas en cause ; la publication réessaie désormais et n'annule plus les autres images. Le run suivant (52283730709) a réussi, publication comprise.

![Pull requests fusionnées](docs/images/27-pull-requests-fusionnees.jpg)

<p align="center"><em>Figure 30 : Pull requests fusionnées</em></p>

![Historique des commits de main](docs/images/28-commits-main.jpg)

<p align="center"><em>Figure 31 : Historique des commits de main</em></p>

## 15. Résultats avant et après

**Tableau 25 : Synthèse**

| Indicateur | Avant | Après |
|---|---|---|
| Erreurs Semgrep (règles du projet) | 4 | 0 |
| Avertissements Semgrep | 14 | 0 |
| Résultats Gitleaks (règles du projet) | 23 | 0 |
| Vulnérabilités des dépendances | 46 (15 CRITICAL) | 0 |
| Image du front, paquets système | 3 CRITICAL, 77 HIGH | 0 |
| Images Java, paquets système (chacune) | 19 HIGH | 0 |
| Conteneur en root | front | aucun conteneur applicatif |
| Actions fixées par SHA | aucune | toutes |
| Droits du jeton | non déclarés au niveau du workflow | lecture par défaut |
| SBOM | aucun | 9 fichiers CycloneDX |
| Provenance | aucune | 8 jar attestés et vérifiés |
| Publication d'une version défectueuse | possible | bloquée par les portes |
| Protection de `main` | aucune | pull request et 3 contrôles obligatoires |

![Run complet de main : portes, images, provenance et publication réussies (run 52283730709)](docs/images/32-run-main-final.jpg)

<p align="center"><em>Figure 32 : Run complet de main : portes, images, provenance et publication réussies (run 52283730709)</em></p>

![Publication des images placée après les portes (PR #6)](docs/images/15-images-apres-les-portes.jpg)

<p align="center"><em>Figure 33 : Publication des images placée après les portes (PR #6)</em></p>

## 16. Limites et risques résiduels

**Tableau 26 : Risques résiduels**

| Limite ou risque | Conséquence | Amélioration possible |
|---|---|---|
| Aucune approbation obligatoire sur `main` | un membre peut fusionner sans relecture | exiger une approbation |
| Tests et scan des images non obligatoires avant fusion | une fusion est possible s'ils échouent ; la publication reste bloquée | les ajouter aux contrôles requis |
| Semgrep analyse en partie `ci.yml` (ligne 35) et trois templates Angular | un défaut peut y passer inaperçu | revue de ces fichiers, autre analyseur |
| Images PostgreSQL, Kafka et Keycloak non analysées | leurs failles restent inconnues | les ajouter à l'analyse Trivy |
| Ports de Kafka (sans authentification) et PostgreSQL publiés par Compose | accessibles depuis le réseau de la machine | les limiter à `127.0.0.1` |
| Conditions d'exploitation étudiées sur le code, sans reproduction | une condition peut avoir été manquée | tests d'exploitation en laboratoire |
| Seuls les jar sont attestés | les images du registre ne le sont pas | attester ou signer les images avec Cosign |
| Les jar analysés par la porte sont reconstruits | ce ne sont pas les fichiers attestés | analyser les artefacts du job de construction |
| Vérification faite dans le même workflow | elle ne remplace pas un contrôle au déploiement | vérifier avant de déployer |
| Failles HIGH hors KEV non bloquantes | elles peuvent être publiées | durcir la règle, fixer des délais de correction |
| `customer-service` et `ebank-service` sans contrôle de jeton complet | protégés seulement par la passerelle | jeton de service et contrôle dans chaque service |
| Anciennes valeurs de démonstration dans l'historique | lisibles, mais plus acceptées | réécrire l'historique pour un dépôt réel |
| Bot Discord sans authentification | à n'activer qu'en démonstration | authentifier les utilisateurs |
| Pièces d'identité non chiffrées en base | n'utiliser que des documents fictifs | chiffrement et durée de conservation |
| Règles Semgrep du registre et outils Python non fixés par empreinte | résultats susceptibles de changer | figer les règles |
| Détection par motifs et base de vulnérabilités | faux négatifs possibles | revue de code et analyses périodiques |
| Artefacts GitHub à durée limitée | les rapports des prochains runs expirent | les archiver à chaque version |
| Chatbot non testé de bout en bout | comportement non vérifié avec les nouvelles versions | essai avec une clé de test |

L'application contient des limites connues : elle ne doit pas être exposée publiquement.

## 17. Conclusion

Le projet a transformé un dépôt sans contrôle de sécurité en une chaîne où le code, les secrets, les dépendances, les Dockerfiles et les images sont analysés à chaque push, où une version défectueuse n'est pas publiée et où l'origine des jar peut être vérifiée.

Trois enseignements ressortent. Un job vert ne suffit pas : il faut lire les rapports, car une règle par défaut peut ne rien voir et un contrôle peut être placé de manière à ne rien bloquer. La plupart des failles venaient de composants jamais choisis directement, d'où l'intérêt du SBOM. Enfin, chaque outil répond à une question différente : l'analyse trouve des défauts connus, la provenance prouve une origine, et aucune des deux ne garantit à elle seule que le logiciel est sûr.

Les prochaines étapes sont l'attestation des images, l'analyse des images tierces et le contrôle du jeton dans chaque service.

---

## Annexe : guide d'utilisation de l'application

### A.1 Prérequis

Java 21, Maven 3.9+, Node 20+ (npm), Docker + Docker Compose. Ports utilisés : 4200, 5432, 8056–8062, 8180, 8761, 9092, 9999.

### A.2 Lancement

Les mots de passe et secrets d'infrastructure sont générés dans `.env` (ignoré par Git) par `./scripts/init-env.sh`, appelé par `start-all.sh`.
Avant un lancement manuel avec Docker Compose, exécuter `./scripts/init-env.sh`.

```bash
./scripts/start-all.sh --with-bot   # Docker (Postgres, Kafka, Keycloak) + microservices + Angular (+ chatbot)
# ~3 minutes la premiere fois (compilation des jars), ~1 minute ensuite
# puis ouvrir http://localhost:4200
./scripts/stop-all.sh               # arret des services (docker compose down pour arreter l'infrastructure)
```

Options : `--with-bot` demarre aussi le chatbot (cle LLM requise, voir ci-dessous) ; `--rebuild` force la recompilation.
Les jars ne sont recompiles que si une source a change.

**Machine modeste (7 Go de RAM)** : le script compile les jars une seule fois, lance chaque service avec un tas Java limite
(`-Xmx220m`), les demarre l'un apres l'autre et sert Angular en fichiers statiques (sans `ng serve`). Fermer les applications
gourmandes (IDE, navigateur) pendant le demarrage. Ne pas utiliser `mvn spring-boot:run` pour tous les services en meme temps
(deux JVM par service : la machine sature).

Logs : dossier `logs/`. Etat des services : http://localhost:8761 (Eureka).

#### Chatbot (ebank-bot)

Le bot utilise un LLM via l'API compatible OpenAI de Groq (modele `openai/gpt-oss-120b`) et appelle les outils MCP de
`customer-service` et `ebank-service`. Il a besoin d'une cle API : copier
[ebank-bot/src/main/resources/application-local.properties.example](ebank-bot/src/main/resources/application-local.properties.example)
en `application-local.properties` (ignore par git) et renseigner `spring.ai.openai.api-key`.
Le bot doit etre demarre **apres** `customer-service` et `ebank-service` (le script respecte cet ordre).

Test rapide (conseiller) :
`curl -H "Authorization: Bearer <jeton>" -G --data-urlencode "query=Donne la liste des clients" http://localhost:9999/EBANK-BOT/chat`,
ou la page **Assistant IA** de l'application.

Lancement manuel : `docker compose up -d`, puis pour chaque dossier (`discovery-service` en premier)
`mvn -q package -DskipTests && java -Xmx220m -jar target/*.jar`, et `npm install && npx ng serve` dans `angular-front`.

#### Lancement avec Docker (toute l'application en conteneurs, Linux)

```bash
# 1) produire les jars
for s in *-service ebank-bot; do mvn -B -DskipTests -f $s/pom.xml clean package; done
# 2) construire les images et démarrer (infrastructure + microservices + front)
docker compose -f docker-compose.yml -f docker-compose.apps.yml up -d --build
# avec le chatbot (fichier de clés requis, voir plus haut)
docker compose -f docker-compose.yml -f docker-compose.apps.yml --profile bot up -d --build
# arrêt
docker compose -f docker-compose.yml -f docker-compose.apps.yml --profile bot down
```

Les conteneurs applicatifs utilisent le réseau de l'hôte (`network_mode: host`, fonctionnement Linux). Ne pas lancer en même temps
`start-all.sh` : les ports sont les mêmes. Compter environ 2 à 3 minutes de démarrage sur une machine de 7 Go ; le bot peut redémarrer
quelques fois tant que les serveurs MCP ne répondent pas.

#### Installation existante (volume PostgreSQL déjà créé)

`infra/postgres/init.sql` ne s'exécute que sur un volume vide. Si vous aviez déjà lancé une version précédente, créez les trois nouvelles bases, sinon Keycloak ne démarre pas :

```bash
docker compose up -d postgres
for db in customer_db ebank_db keycloak_db; do docker exec ebank-postgres psql -U ebank -d postgres -c "CREATE DATABASE $db"; done
```

Le rôle `ANALYSTE` et le compte `analyste1` ne sont importés que dans un Keycloak neuf. Sur un realm existant, créez-les dans la console d'administration.

Autre possibilité : `docker compose down -v` puis relancer (**toutes les données sont effacées**).

### A.3 Configuration de Kafka

Broker unique en mode **KRaft** (sans ZooKeeper), défini dans [docker-compose.yml](docker-compose.yml), accessible sur `localhost:9092`.

| Élément | Valeur |
|---|---|
| Topics | `credit.created`, `credit.advised` (accord du conseiller sur un gros crédit), `credit.decided` (créés par `credit-service`, 3 partitions) ; `customer.approved` (ouverture de compte : `customer-service` publie, `ebank-service` consomme) |
| Clé du message | **référence de la demande** : les événements d'une même demande restent ordonnés |
| Contenu | JSON avec un `eventId` (UUID unique), `type`, `reference`, `customerId`, `amount`, `status`, `decisionReason`, dates… |
| Publication | **après le commit** en base (`@TransactionalEventListener(AFTER_COMMIT)`) : jamais d'événement pour une demande non enregistrée |
| Producteur | `acks=all`, idempotence activée |
| Consommateurs | groupes distincts : `notification-service` et `audit-service` ; `auto-offset-reset=earliest`, offsets validés après traitement |
| Idempotence | table `notification` avec contrainte `UNIQUE(event_id)` (idem pour l'audit) |

Observer les messages :

```bash
docker exec ebank-kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 \
  --topic credit.decided --from-beginning --property print.key=true
```

### A.4 Comptes de démonstration (Keycloak, realm ebank)

| Utilisateur | Mot de passe | Rôle |
|---|---|---|
| `hicham` | `hicham123` | CLIENT (Hicham Ouaouche) |
| `yassmine` | `yassmine123` | CLIENT (Yassmine Ouaouche) |
| `aziz` | `aziz123` | CLIENT (Aziz Ouaouche) |
| `hajar` | `hajar123` | CLIENT (Hajar Rammache) |
| `youssef` | `youssef123` | CLIENT (Youssef Gouttai) |
| `conseiller1` | `conseiller1123` | CONSEILLER (Karim Alaoui) |
| `admin1` | `admin1123` | ADMIN, agent conformité (Nadia Bennani) : validation des nouveaux dossiers |
| `analyste1` | `analyste1123` | ANALYSTE, analyste risque (Omar Tazi) : seconde validation des gros crédits |

Console d'administration Keycloak : http://localhost:8180 (utilisateur `admin`, mot de passe `KEYCLOAK_ADMIN_PASSWORD` du fichier `.env`). Le realm est importé automatiquement depuis
[infra/keycloak/ebank-realm.json](infra/keycloak/ebank-realm.json). Ces comptes sont des **données fictives de démonstration**.

#### Ouverture de compte (inscription et validation)

Le principe suit le parcours « connaître son client » des banques : créer un accès ne donne aucun droit, c'est la validation humaine du dossier qui ouvre le compte.

```mermaid
sequenceDiagram
    actor P as Prospect
    participant K as Keycloak
    participant C as customer-service
    actor A as Agent conformité
    participant E as ebank-service
    P->>K: inscription (identifiant, e-mail, mot de passe)
    Note over P,K: connecté, mais sans aucun rôle
    P->>C: dépôt du dossier (CIN, naissance, téléphone, adresse, pièce d'identité)
    A->>C: accepte, ou refuse avec un motif
    C->>C: crée le client
    C->>K: attribue le rôle CLIENT
    C-->>E: événement Kafka customer.approved
    E->>E: ouvre un compte courant à solde nul
    Note over P: l'espace client s'ouvre sans reconnexion
```

Règles appliquées : demandeur majeur, un seul dossier par utilisateur, CIN unique, motif obligatoire en cas de refus (le demandeur peut corriger et renvoyer),
décision enregistrée avec son auteur et sa date. Si Keycloak est indisponible, l'acceptation est annulée.
La pièce d'identité est obligatoire (JPEG, PNG ou PDF, 2 Mo maximum), son format est lu dans le fichier lui-même et seul l'agent conformité peut la consulter. La protection contre les essais répétés de mot de passe est activée.
La vérification de l'adresse e-mail n'est pas activée (elle demande un serveur SMTP).

#### Séparation des tâches et « quatre yeux »

| Rôle | Décide | Ne peut pas |
|---|---|---|
| Agent conformité (`ADMIN`) | ouverture d'un compte | accorder un crédit |
| Conseiller | crédits ; à partir de 100 000 MAD, première validation seulement | valider un dossier d'ouverture |
| Analyste risque | seconde validation des gros crédits | accéder aux clients et aux comptes |

Pour un gros crédit accepté par le conseiller, la demande reste « En attente » pour le client, qui n'est pas notifié avant la décision de l'analyste.
La seconde validation doit venir d'une autre personne, et l'accord comme la décision sont journalisés. Un refus du conseiller est définitif.
Le seuil se règle avec `ebank.credit.second-approval-threshold` (credit-service). Les vérifications réelles d'une banque (biométrie, listes de sanctions, origine des fonds) ne sont pas reproduites.

### A.5 API (via la Gateway)

| Méthode | Route | Droit |
|---|---|---|
| POST | `/CREDIT-SERVICE/credits` | CLIENT : dépose une demande (`amount`, `durationMonths`) |
| GET, POST, PUT, DELETE | `/CUSTOMER-SERVICE/customers[/{id}]` | CONSEILLER : création, lecture, modification, suppression d'un client |
| GET | `/CREDIT-SERVICE/credits/me` | CLIENT : ses propres demandes |
| GET | `/CREDIT-SERVICE/credits/{ref}` | propriétaire, CONSEILLER ou ANALYSTE (sinon **403**) |
| GET | `/CREDIT-SERVICE/credits?status=&from=&to=` | CONSEILLER, ANALYSTE |
| PUT | `/CREDIT-SERVICE/credits/{ref}/decision` | CONSEILLER, puis ANALYSTE pour un gros crédit : `ACCEPTED` ou `REFUSED` (+ motif obligatoire si refus) |
| GET | `/CREDIT-SERVICE/credits/policy` | CONSEILLER, ANALYSTE : seuil de la seconde validation |
| GET | `/CREDIT-SERVICE/credits/stats?from=&to=` | CONSEILLER : compteurs + délai moyen |
| GET | `/NOTIFICATION-SERVICE/notifications/me` | CLIENT : ses notifications |
| GET | `/AUDIT-SERVICE/audit/{ref}` | CONSEILLER, ANALYSTE : historique d'une demande |
| GET, POST | `/CUSTOMER-SERVICE/onboarding/me` | utilisateur connecté : son dossier (`multipart`, avec `document`) |
| GET | `/CUSTOMER-SERVICE/onboarding/admin/applications/{id}/document` | ADMIN : pièce d'identité |
| GET | `/CUSTOMER-SERVICE/onboarding/admin/applications` | ADMIN : liste des dossiers |
| PUT | `/CUSTOMER-SERVICE/onboarding/admin/applications/{id}/decision` | ADMIN : `approved`, `reason` |

#### Mise à jour en temps réel

Les écrans se mettent à jour sans rechargement grâce aux Server-Sent Events :

| Flux (via la Gateway) | Qui reçoit |
|---|---|
| `GET /CREDIT-SERVICE/credits/stream` | conseiller : toutes les demandes ; client : les siennes uniquement |
| `GET /NOTIFICATION-SERVICE/notifications/stream` | client : ses nouvelles notifications |

L'événement est diffusé après le commit en base. Le jeton Keycloak est envoyé dans l'en-tête `Authorization` (lecture avec `fetch`), et la connexion est rétablie automatiquement après une coupure. Les abonnements sont gardés en mémoire : avec plusieurs instances d'un service, il faudrait les alimenter depuis Kafka.

### A.6 Sécurité de l'application

- **Gateway** : resource server OAuth2, `401` sans jeton valide ; `/CUSTOMER-SERVICE/**` et `/EBANK-SERVICE/**` réservés au rôle CONSEILLER, sauf `/CUSTOMER-SERVICE/onboarding/**` (utilisateur connecté, routes `admin` réservées au rôle ADMIN) ; `/*/mcp` jamais exposé ; toute route non déclarée est refusée. Un utilisateur inscrit mais non validé n'accède ni aux crédits, ni aux notifications, ni aux clients.
- **Chaque service** (credit, notification, audit, et l'ouverture de compte de `customer-service`) revalide le JWT et applique ses droits avec `@PreAuthorize` : la sécurité ne dépend pas uniquement de la Gateway.
- **Identité** : le propriétaire d'une demande est le `sub` du JWT (canal Angular) ou le client associé au compte Telegram (canal Telegram). Il n'est jamais lu dans le corps d'une requête ni fourni par le bot ou le LLM.
- **Endpoint MCP** : `/mcp` de `credit-service` exige le rôle `BOT` (compte de service Keycloak `ebank-bot`, flux `client_credentials`). Sans jeton : 401 ; jeton d'un client ou d'un conseiller : 403 ; la Gateway ne l'expose pas.
- **Assistant IA** : il dispose des outils clients/comptes de la banque, donc `/EBANK-BOT/**` est réservé aux conseillers. Les outils de dépôt (`telegram_*`) sont **masqués au LLM** (`McpToolFilter`) : seul le code Java du bot les appelle, après confirmation.
- **Angular** : connexion par redirection vers Keycloak (aucun mot de passe dans l'application), jeton ajouté par un intercepteur HTTP. Les gardes de routes ne servent qu'à l'affichage, les droits réels sont côté serveur.

Limites connues :
- Le bot **Discord** (code du projet précédent) utilise toujours l'agent IA avec les outils clients/comptes et n'est pas authentifié : ne l'activer qu'en environnement de démonstration.
- Les pièces d'identité sont stockées en base sans chiffrement applicatif ni durée de conservation : n'utiliser que des documents fictifs.
- Hors ouverture de compte, `customer-service` ne vérifie le rôle que pour modifier ou supprimer un client ; la lecture et la création, comme tout `ebank-service`, ne sont protégées que par la Gateway : leurs ports ne doivent pas être exposés.
- La politique de mot de passe (7 caractères, 1 chiffre) est alignée sur les comptes de démonstration : à renforcer avant une mise en ligne.

### A.7 Parcours Telegram (MCP)

#### Fonctionnement

1. **Association** : le client connecté à Angular ouvre **Mon Telegram** et génère un code à usage unique (8 caractères, valable 10 minutes).
   La page affiche un **QR code** (lien profond `https://t.me/<bot>?start=CODE`) : le client le scanne avec l'appareil photo de son téléphone, Telegram s'ouvre sur le bot, un appui sur **Démarrer** envoie `/start CODE`.
   Sans QR code, il envoie `/lier CODE` au bot. Dans les deux cas, `credit-service` associe l'identifiant Telegram à l'identité Keycloak (`sub`) de ce client et la page Angular passe à « Associé » (interrogation toutes les 3 s).
   Le nom du bot utilisé pour le lien se règle par `telegram.bot-username` (variable d'environnement `TELEGRAM_BOT_USERNAME`).
2. **Dépôt** : `/credit` → le bot demande le montant, puis la durée, affiche un **récapitulatif** et attend **OUI** (explicite).
   `NON`, `/annuler`, un message ambigu, un délai de 10 minutes ou un redémarrage du bot : **aucune demande n'est créée**.
3. **Appel MCP** : après le OUI, le bot appelle l'outil `telegram_submit_credit_request` de `credit-service` (jeton Keycloak du compte de service `ebank-bot`)
   et renvoie la **référence** au client. Le même `CreditService` que pour Angular valide la demande, l'enregistre et publie l'événement Kafka.
   Une fois le compte associé, la page **Mon Telegram** affiche directement le **chat du bot** (même conversation et même brouillon que dans Telegram) :
   le client peut déposer sa demande sans quitter l'application bancaire (`POST /EBANK-BOT/web-chat/message`, JWT du client validé par le bot, rôle CLIENT, identité retrouvée par l'association enregistrée).
4. La demande apparaît dans l'**espace Angular du client** et chez le conseiller (canal « Telegram »), alimente le tableau de bord, les notifications et l'audit.

La conversation est une **machine à états déterministe** (pas de LLM) : un modèle de langage ne peut pas déposer une demande sans confirmation.
Seules les conversations privées sont acceptées (dans un groupe, l'identifiant de conversation est partagé).

Outils MCP exposés par `credit-service` (rôle `BOT`) : `telegram_link_status`, `telegram_link_account`, `telegram_submit_credit_request`.
Aucun n'accepte d'identifiant de client.

#### Configuration du bot

1. Sur Telegram, créer un bot avec **@BotFather** (`/newbot`) et copier son token.
2. Dans `ebank-bot/src/main/resources/application-local.properties` (ignoré par git, voir le fichier `.example`) :
   ```properties
   telegram.enabled=true
   telegram.token=<token du bot>
   ```
   Ne jamais committer ce fichier ni partager le token.
3. `./scripts/start-all.sh --with-bot`, puis dans Telegram : `/start`.

Le dépôt Telegram ne nécessite **aucune clé LLM** (la clé `spring.ai.openai.api-key` ne sert qu'à l'assistant IA des conseillers).

#### Scénario de démonstration à deux canaux

1. `hicham` (Angular) : **Mes demandes** → déposer 50 000 MAD / 24 mois, noter la référence.
2. `hicham` (Angular) : **Mon Telegram** → générer un code, scanner le QR code (ou Telegram : `/lier CODE`), puis `/credit`, `50000`, `36`, `OUI`.
3. `conseiller1` : **Demandes de crédit** : les deux demandes de `hicham` sont listées, avec les canaux Angular et Telegram. Traiter celle de Telegram.
4. Tableau de bord mis à jour ; côté client, le statut et la notification apparaissent. `yassmine` ne voit rien de tout cela (403).
5. Arrêter `notification-service`, traiter une demande, le redémarrer : la notification arrive. `./scripts/replay-event.sh <référence>` : pas de doublon.

### A.8 Scénarios fonctionnels à tester

**Automatique** (API, services démarrés) : `./scripts/test-scenarios.sh` exécute 23 vérifications : dépôt, validation des montants,
isolation entre clients (403), accès refusés (tableau de bord, décision, audit, `/mcp`), refus sans motif (400), décision définitive (409),
notification reçue et historique d'audit.

**Parcours Telegram côté serveur** (attention : le script dissocie à la fin le compte Telegram du client de test) : `python3 scripts/test-telegram.py` : sécurité de `/mcp`, association du compte (code à usage unique),
validation, dépôt, isolation entre clients, décision, notification, audit et dissociation. Il appelle les outils MCP comme le fait le bot.
La conversation (confirmation explicite, annulation, expiration, interruption) est couverte par les tests unitaires de `ebank-bot` (voir A.11).

**Manuel (démonstration)** :

1. Connectez-vous en `hicham`, onglet **Mes demandes** : renseignez montant et durée, vérifiez le récapitulatif, **Confirmer**. Notez la référence.
2. Connectez-vous en `conseiller1` : la demande apparaît dans **Demandes de crédit**. Cliquez sur **Traiter**, acceptez ou refusez (motif obligatoire pour un refus).
3. **Tableau de bord** : compteurs (en attente / acceptées / refusées), délai moyen, filtre sur la période de dépôt.
4. Retour en `hicham` : le statut est à jour dans **Mes demandes** et une notification apparaît (badge dans le menu).
5. **Isolation** : `yassmine` ne voit pas cette demande ; `GET /credits/{ref}` avec son jeton renvoie 403 ; `hicham` obtient 403 sur le tableau de bord et sur la décision.
6. **Consommateur arrêté** : arrêtez `notification-service`, traitez une demande, redémarrez-le (`cd notification-service && mvn spring-boot:run`) : la notification est créée au redémarrage (offsets Kafka conservés).
7. **Rejeu** : `./scripts/replay-event.sh <référence>` republie le même événement. Le log affiche « Doublon ignoré » et le client n'a toujours qu'une notification.
8. **Telegram (voir A.7)** : associez le compte, envoyez `/credit`, confirmez par OUI ; la demande apparaît dans l'espace Angular et chez le conseiller (canal « Telegram »).
9. **Extension (audit)** : bouton « historique » d'une demande côté conseiller, ou `GET /AUDIT-SERVICE/audit/{ref}`.

### A.9 Extension choisie : journal d'audit

`audit-service` est un consommateur Kafka **indépendant** (groupe propre, base propre) qui enregistre chaque événement de dépôt et de décision.
Le conseiller consulte l'historique d'une demande par sa référence (page *Demandes de crédit* > icône horloge, ou `GET /audit/{ref}`).
Les événements rejoués ne sont pas dupliqués (contrainte d'unicité sur `eventId`).

### A.10 Structure du dépôt

```
docker-compose.yml          Postgres, Kafka (KRaft), Keycloak
docker-compose.apps.yml     microservices et front en conteneurs
docker/                     Dockerfiles (service Java, front Angular) et configuration Nginx
.github/workflows/          pipeline CI/CD (ci.yml) et analyses de sécurité (security.yml)
.semgrep/                   règles SAST du projet (.gitleaks.toml : règles de secrets)
scripts/ci/                 portes de sécurité, SBOM, vérification de la provenance
docs/                       menaces, politique, résultats des analyses, images de ce rapport
infra/                      realm Keycloak, script d'initialisation des bases
discovery-service/          Eureka
gateway-service/            Spring Cloud Gateway + sécurité JWT
customer-service/  ebank-service/   services existants (clients, comptes)
credit-service/             demandes de crédit, événements Kafka
notification-service/       notifications (consommateur idempotent)
audit-service/              journal d'audit (extension)
ebank-bot/                  agent IA (Discord, Telegram)
angular-front/              application Angular (Keycloak)
scripts/                    start/stop, scénarios de test, rejeu d'événement
```

### A.11 Tests

| Module | Tests | Ce qui est vérifié |
|---|---|---|
| credit-service | 10 | bornes du montant et de la durée, motif de refus, décision définitive, quatre yeux |
| notification-service | 3 | idempotence, événement incomplet |
| audit-service | 3 | journalisation unique, message illisible |
| ebank-bot | 16 | conversation de dépôt, démarrage sans clés ni serveurs externes, accès à l'assistant (401, 403, 200) |
| customer-service | 15 | majorité, dossier unique, motif de refus, décision unique, attribution du rôle, pièce d'identité, CRUD des clients et droits |
| discovery, gateway, ebank | 1 chacun | démarrage du contexte |
| angular-front | 9 | menus et accès par rôle, composants |

```bash
mvn -f credit-service/pom.xml verify          # idem pour chaque service
cd angular-front && npm ci && npx ng test --watch=false
./scripts/test-scenarios.sh                   # 23 vérifications de bout en bout (application démarrée)
./scripts/analyser.sh                         # contrôles de sécurité de la CI, en local (--images en option)
```
