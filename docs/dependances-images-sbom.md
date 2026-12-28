# Dépendances, SBOM et conteneurs

Outils : Trivy 0.77.0 et Syft 1.58.0, installés avec une empreinte SHA-256 écrite dans le dépôt
([`installer-outils.sh`](../scripts/ci/installer-outils.sh)) : la chaîne de publication de Trivy a été
compromise en mars 2026 (GHSA-69fq-xp46-6x23). Les numéros « run » sont les exécutions GitHub Actions.

## 1. Configuration

| Analyse | Commande | Rapport |
|---|---|---|
| Dépendances Java (jar construits) | `trivy rootfs --scanners vuln` | `deps-java.json` |
| Dépendances npm | `trivy fs --scanners vuln` | `deps-npm.json` |
| Dockerfiles | `trivy config docker` | `config.json` |
| Images | `trivy image --scanners vuln` | `image-<service>.json` |
| SBOM | `syft scan … -o cyclonedx-json` puis `trivy sbom` | `sbom/*.cdx.json` (artefact `sbom-cyclonedx`) |

[`vulns.py`](../scripts/ci/vulns.py) distingue les dépendances directes des transitives (arbres Maven), ajoute la
liste CISA KEV et le score EPSS, écrit `matrice.csv` et applique la porte.

## 2. Avant et après

État initial : étiquette `baseline`, analysée avec la même version de Trivy (run 52272311758).

| | Avant | Après (run 52283730709) |
|---|---|---|
| Vulnérabilités distinctes des dépendances | 46 (15 CRITICAL, 17 HIGH, 13 MEDIUM, 1 LOW) | 0 |
| Images Java, paquets système (chacune) | 19 HIGH, 22 MEDIUM, 13 LOW | 0 |
| Images Java, bibliothèques (CRITICAL) | 1 à 10 selon le service | 0 |
| Image du front, système | 3 CRITICAL, 77 HIGH, 109 MEDIUM, 49 LOW | 0 |
| Défauts de Dockerfile HIGH | 1 (conteneur root) | 0 |

Les 46 vulnérabilités de départ étaient toutes dans des dépendances Maven **transitives** ; aucune n'était dans KEV.
« 0 » signifie : aucune vulnérabilité connue de la base de Trivy le jour de l'analyse.

## 3. Corrections

| Correction | Fichiers |
|---|---|
| Spring Boot 4.1.4 pour les huit services | `*/pom.xml` |
| Versions forcées : snappy-java, lz4-java, Guava, HttpClient 4.5.14 | `*/pom.xml` (`dependencyManagement`) |
| Images de base fixées par empreinte, `apk upgrade` à la construction | `docker/*.Dockerfile` |
| Front : `nginx-unprivileged`, utilisateur 101, `HEALTHCHECK` | `docker/front.Dockerfile` |

Après correction, les huit services passent `mvn verify`, et l'application complète en conteneurs réussit les
23 vérifications de [`test-scenarios.sh`](../scripts/test-scenarios.sh).

## 4. Priorisation

Règle automatique : **P1** si KEV, ou EPSS ≥ 0,10, ou CRITICAL avec correctif ; **P2** si CRITICAL sans
correctif ou HIGH avec correctif ; **P3** sinon. La règle ne connaît ni l'exposition ni l'usage réel : ces trois
dernières colonnes sont une analyse manuelle d'un échantillon de l'état initial, faite à partir des arbres Maven,
du code et de la configuration.

| CVE (paquet) | CVSS / EPSS / KEV | Présence | Exposition | Utilisation effective | Impact retenu | Priorité |
|---|---|---|---|---|---|---|
| CVE-2026-65637 (`tomcat-embed-core` 11.0.24) | 9,8 / 0,013 / non | 7 services | par la passerelle | serveur utilisé, mais sans TLS : condition absente | faible ici | P1 |
| CVE-2026-59414 (`spring-boot-security`) | 9,1 / 0,008 / non | 6 services | par la passerelle | le code n'utilise ni `EndpointRequest` ni `PathRequest` | faible ici | P1 |
| CVE-2026-111108 (`kafka-clients`) | 9,1 / 0,006 / non | 5 services | interne | nos services sont des clients : il faudrait un broker hostile | faible ici | P1 |
| CVE-2026-84939 (`freemarker` 2.3.34) | 9,1 / 0,007 / non | discovery | port 8761, non routé par la passerelle | oui : pages d'Eureka | moyen | P1 |
| CVE-2026-89407 (`jackson-core`) | 7,5 / 0,008 / non | 8 services | par la passerelle | oui : lecture du JSON des requêtes | moyen | P2 |
| CVE-2026-93452 (`snappy-java` 1.1.10.7) | 7,5 / 0,006 / non | 5 services | interne (broker) | non en fonctionnement normal : aucune compression configurée | faible | P2 |
| CVE-2021-44228 (`log4j-core` 2.14.1, labo) | 10 / 1,000 / **oui** | customer (ajout de labo) | par la passerelle | le code n'importe pas Log4j : la journalisation passe par SLF4J et Logback | fort si utilisé | P1 |

- **Présence** : la bibliothèque est dans le jar.
- **Exposition** : un attaquant peut l'atteindre.
- **Exploitabilité** : les conditions précises de la faille sont réunies. Elles n'ont pas été reproduites ici ; elles sont
  comparées au code et à la configuration ci-après. Pour `snappy-java` et Log4j, l'absence d'usage
  constaté réduit le risque mais ne dispense pas de corriger : un changement de configuration suffirait.

### Conditions d'exploitation des 34 CVE de l'état initial

Les 46 lignes de l'état initial (paquet, version, CVE) correspondent à **34 CVE distinctes**. Pour chacune, la
condition décrite par l'avis a été comparée au code et à la configuration : **27** ont des conditions non réunies,
**2** des conditions plausibles, **4** supposent qu'un serveur contacté (service interne ou broker) soit hostile et **1** reste
à vérifier. Cette lecture porte sur le code de l'application, pas sur l'usage interne de chaque bibliothèque, et
aucune faille n'a été reproduite. Elle ne dispense pas de corriger : toutes l'ont été.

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
| CVE-2026-89407 | `jackson-core` | nombre transmis sous forme de texte très long | les requêtes ont des champs numériques (montant d'un crédit) | **plausibles** |
| CVE-2026-89425 | `jackson-core` | analyseur créé à partir d'un `DataInput` | non utilisé par le code | non réunies |
| CVE-2026-68497 | `jackson-databind` | champ `Duration` ou `XMLGregorianCalendar` | aucun champ de ce type | non réunies |
| CVE-2026-19032 | `jackson-databind` | champ `java.nio.file.Path` | aucun champ de ce type | non réunies |
| CVE-2026-83557 | `jackson-databind` | `@JsonTypeInfo` sur un type très général | aucune annotation | non réunies |
| CVE-2026-91776 | `jackson-databind` | `@JsonTypeInfo` avec `defaultImpl` | aucune annotation | non réunies |
| CVE-2026-91777 | `jackson-databind` | `@JsonIdentityInfo` | aucune annotation | non réunies |
| CVE-2026-108106 | `snappy-java` | décompression d'un message forgé | un consommateur Kafka décompresse ce qu'il reçoit ; broker sans authentification | **plausibles** |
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

## 5. SBOM

| Service | Composants | Dépendances Maven directes |
|---|---|---|
| audit-service | 144 | 8 |
| credit-service | 167 | 9 |
| customer-service | 180 | 14 |
| discovery-service | 125 | 2 |
| ebank-bot | 214 | 12 |
| ebank-service | 195 | 14 |
| gateway-service | 139 | 4 |
| notification-service | 144 | 8 |
| front | 49 | |

Format CycloneDX 1.7, un fichier par service, archivé à chaque exécution.

| Document | Question à laquelle il répond | Limite |
|---|---|---|
| SBOM | de quoi l'artefact est-il composé ? | ne dit pas ce qui est vulnérable |
| Rapport de vulnérabilités | quels composants ont une faille connue aujourd'hui ? | change avec la base de vulnérabilités |
| Attestation de provenance | qui a construit cet artefact, depuis quel dépôt et quel commit ? | ne dit pas que le code est sûr |

## 6. Scénario : dépendance vulnérable bloquée

- **Risque** : exécution de code à distance par une bibliothèque de journalisation (Log4Shell).
- **Outil et configuration** : Trivy, porte dépendances (CRITICAL ou KEV avec correctif).
- **Procédure** : branche `lab/dependance-vulnerable`, ajout de `log4j-core` 2.14.1 à `customer-service`.
- **Résultat observé** (run 52277610919) : porte fermée sur CVE-2021-44228 et CVE-2021-45046 (KEV, EPSS 1,000) ;
  aucune image construite ni publiée.
- **Impact** : prise de contrôle du service si la bibliothèque traitait une saisie d'utilisateur.
- **Correction** : retrait de la dépendance.
- **Retest** (run 52278846173) : pipeline vert.

## 7. Scénario : Dockerfile en root bloqué

- **Risque** : une faille du serveur web donne les droits `root` dans le conteneur.
- **Outil et configuration** : `trivy config`, porte sur les défauts HIGH et CRITICAL.
- **Procédure** : branche `lab/defaut-docker`, retour à `nginx:1.27-alpine` sans utilisateur.
- **Résultat observé** (run 52277619087) : porte fermée sur DS-0002 ; les images ne sont pas construites.
- **Correction** : Dockerfile durci.
- **Retest** (run 52278858584) : pipeline vert.

## 8. Scénario : image vulnérable bloquée

- **Risque** : paquets système avec des failles exploitées activement.
- **Outil et configuration** : `trivy image`, même règle que pour les dépendances.
- **Procédure** : branche `lab/image-vulnerable`, ancienne base Nginx sans correctifs mais avec `USER 101`, pour
  passer la porte Dockerfile.
- **Résultat observé** (run 52279304877) : porte Dockerfile ouverte, porte images fermée sur l'image du front
  (3 CRITICAL, 77 HIGH ; `brotli-libs` CVE-2026-111497 et `libxslt` CVE-2026-125350 dans KEV).
- **Impact** : publication d'une image attaquable avec des exploits connus.
- **Correction** : base récente fixée par empreinte et `apk upgrade`.
- **Retest** (run 52282337261) : pipeline vert sur la même branche.

## 9. Limites

- La porte ne bloque pas une faille HIGH avec correctif hors KEV : elle reste dans la matrice.
- Les jar analysés par la porte sont reconstruits dans le job d'analyse ; ce ne sont pas les fichiers attestés.
- `apk upgrade` rend deux constructions de dates différentes non identiques.
- La base de vulnérabilités évolue : un commit vert aujourd'hui peut devenir rouge sans changer.
