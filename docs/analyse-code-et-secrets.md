# Analyse du code (SAST) et détection des secrets

Outils : Semgrep 1.190.0 et Gitleaks 8.30.1, exécutés par
[`security.yml`](../.github/workflows/security.yml). Les numéros « run » ci-dessous sont les exécutions
GitHub Actions où les résultats sont consultables.

## 1. Configuration

| Outil | Règles | Sorties |
|---|---|---|
| Semgrep | `p/default`, `p/java`, `p/typescript`, `p/dockerfile`, `p/docker-compose`, `p/github-actions` et [`.semgrep/ebank.yml`](../.semgrep/ebank.yml) | `semgrep.json`, `semgrep.sarif` (artefact `rapport-semgrep`) |
| Gitleaks | règles par défaut et deux règles propres au projet ([`.gitleaks.toml`](../.gitleaks.toml)), valeurs masquées | `gitleaks.json` (artefact `rapport-gitleaks`) |

## 2. État initial avec les règles par défaut (run 52203371522)

- Semgrep : 14 avertissements (10 actions GitHub désignées par un tag modifiable, 4 sur `test-telegram.py`).
- Gitleaks : **0 résultat**, alors que des mots de passe de démonstration étaient dans le dépôt.

Les règles génériques ne suffisent pas : elles ne voient ni le CORS ouvert, ni les routes sans
authentification, ni les mots de passe courts écrits dans les configurations. D'où les règles du projet.

## 3. État avec les règles du projet (run 52203867348)

Semgrep : 18 résultats, dont 4 `ERROR`.

| Constat | Fichier | Impact | Correction |
|---|---|---|---|
| CORS ouvert à toutes les origines | `gateway-service/.../application.yml` | un site tiers peut appeler l'API depuis le navigateur d'un utilisateur | origine limitée à `http://localhost:4200` |
| Mémoire de conversation partagée | `EbankAIAgent.java` | un utilisateur peut obtenir des données d'un autre | une mémoire par utilisateur authentifié |
| Routes sans authentification (bot) | `BotSecurityConfig.java` | l'assistant IA est utilisable sans rôle | rôle `CONSEILLER` exigé |
| Routes sans authentification (clients) | `customer-service/.../SecurityConfig.java` | routes internes exposées à qui atteint le service | exception documentée, risque résiduel |

Gitleaks : 23 secrets signalés (8 mots de passe de comptes de démonstration, 15 secrets dans des
configurations, dont 2 faux positifs).

## 4. Faux positifs

| Signalement | Pourquoi c'est un faux positif | Traitement |
|---|---|---|
| `urllib` dynamique dans `test-telegram.py` (4) | l'adresse est une constante locale | `nosemgrep` sur les lignes concernées |
| `password=Mot de passe` dans le thème Keycloak (2) | libellés traduits | exception limitée au dossier des messages |
| `${VARIABLE:?lancer …}` dans Docker Compose (5) | syntaxe de variable obligatoire | exception sur le motif exact |
| `os.environ[...]` dans `test-telegram.py` (1) | lecture d'une variable d'environnement | exception sur le motif exact |

## 5. Solution de gestion des secrets

Les valeurs sont générées par `./scripts/init-env.sh` dans un fichier `.env` ignoré par Git, puis lues par
les services, Docker Compose et l'import du realm Keycloak. Les valeurs du commit d'import ne sont plus
acceptées ; leurs empreintes exactes sont listées dans `.gitleaksignore`.

Vérifications faites en local : Keycloak délivre un jeton avec le secret de `.env` et refuse le texte
`${...}` non remplacé ; `customer-service` démarre et se connecte à PostgreSQL avec le mot de passe de `.env`.
L'application complète en conteneurs a ensuite été relancée avec des secrets générés : les 23 vérifications de
[`test-scenarios.sh`](../scripts/test-scenarios.sh) réussissent (sans le chatbot, qui demande une clé LLM).

## 6. Après correction (run 52206819511)

| | Avant | Après |
|---|---|---|
| Semgrep `ERROR` | 4 | 0 |
| Semgrep `WARNING` | 14 | 10, puis 0 après le durcissement du pipeline (run 52280229378) |
| Gitleaks | 23 | 0 |

Une première correction laissait 1 erreur Semgrep (commentaire `nosemgrep` placé sur la mauvaise ligne)
et 6 faux positifs Gitleaks. La lecture des résultats de la CI, et pas seulement de son statut vert,
a permis de le voir avant la fusion (run 52206466684).

## 7. Scénario : défaut de code bloqué par la porte SAST

- **Risque** : injection SQL (lecture ou modification de la base) et CORS ouvert.
- **Outil et configuration** : Semgrep, porte bloquante sur la sévérité `ERROR`.
- **Procédure** : sur la branche `lab/defaut-sast`, ajout d'un point d'entrée qui concatène la saisie dans
  la requête SQL, et CORS remis à `*`.
- **Résultat observé** (run 52207629854) : job en échec, `tainted-sql-string` et
  `ebank-cors-toutes-origines` en `ERROR`, `spring-sqli` en `WARNING`.
- **Impact** : un attaquant pourrait modifier la requête et lire les données des autres clients.
- **Correction** : requête paramétrée (`?`) et origine limitée au front.
- **Retest** (run 52208006398) : porte ouverte, 0 erreur.

## 8. Scénario : secret bloqué par la porte secrets

- **Risque** : un secret poussé dans Git est lisible par toute personne ayant accès au dépôt.
- **Outil et configuration** : Gitleaks sur l'historique de la branche, porte bloquante sur tout secret.
- **Procédure** : sur la branche `lab/secret-fictif`, ajout d'un secret **fictif** dans
  `application-labo.properties`.
- **Résultat observé** (run 52207651703) : job en échec, règle `ebank-secret-en-clair`, ligne 2.
- **Fausse correction** (run 52208012267) : la valeur est remplacée par une variable dans un nouveau commit.
  La porte reste fermée, car le secret est toujours dans l'historique.
- **Impact** : supprimer la ligne ne protège rien ; la valeur reste récupérable.
- **Correction** : révoquer le secret, lire la valeur depuis une variable d'environnement et purger
  l'historique de la branche.
- **Retest** (run 52208318334) : porte ouverte, 0 secret.

## 9. Limites

- Les règles par motif peuvent manquer un secret écrit sous une autre forme.
- Gitleaks n'analyse que la branche en cours : chaque branche est contrôlée à son propre push.
- Sans protection de branche, un job rouge n'empêche pas à lui seul une fusion.
- Les routes `permitAll` de `customer-service` restent un risque résiduel.
