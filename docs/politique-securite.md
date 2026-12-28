# Politique de sécurité du pipeline

## 1. Critères de blocage

| Porte | Outil | Bloque quand | Sévérités non bloquantes |
|---|---|---|---|
| SAST | Semgrep | au moins un résultat `ERROR`, `HIGH` ou `CRITICAL` | `WARNING`, `INFO` : affichés dans le résumé, à traiter |
| Secrets | Gitleaks | au moins un secret hors exception documentée | aucune : tout secret bloque |
| Dépendances | Trivy | une vulnérabilité `CRITICAL`, ou exploitée activement (CISA KEV), **qui a un correctif** | les autres : matrice de priorisation P1/P2/P3 |
| Images | Trivy | même règle, sur les paquets système et applicatifs de l'image construite | idem |
| Dockerfiles | Trivy (`config`) | un défaut `HIGH` ou `CRITICAL` (ex. conteneur en root) | `LOW` : absence de `HEALTHCHECK` dans l'image des services, accepté |

Une vulnérabilité sans correctif ne bloque pas (rien ne pourrait ouvrir la porte) : elle reste visible dans la
matrice et doit être réévaluée.

Toutes les portes échouent aussi quand un rapport est absent ou illisible. Les portes dépendances et images échouent
également quand la liste CISA KEV ne peut pas être chargée. L'indisponibilité de l'EPSS est seulement signalée : ce
score sert à classer, pas à bloquer.
Les rapports sont archivés avant l'évaluation de la porte : ils restent consultables après un blocage.

Implémentation : [`scripts/ci/porte.py`](../scripts/ci/porte.py) (SAST, secrets) et
[`scripts/ci/vulns.py`](../scripts/ci/vulns.py) (dépendances, images, Dockerfiles), appelés par
[`.github/workflows/security.yml`](../.github/workflows/security.yml) et, pour les images, par
[`.github/workflows/ci.yml`](../.github/workflows/ci.yml).

Sur `main`, `ci.yml` appelle ces analyses et le job de publication des images les attend (`needs`) :
si une porte est fermée, aucune image n'est publiée.

## 2. Que faire quand une porte bloque

1. Lire l'annotation du job : elle donne la règle, le fichier et la ligne (jamais la valeur d'un secret).
2. Corriger le code ou la configuration, puis pousser la correction.
3. Pour un secret : le **révoquer** d'abord (le retirer du dernier commit ne suffit pas, il reste dans
   l'historique), puis le remplacer par une variable d'environnement.
4. Pour un faux positif : ajouter une exception selon les règles ci-dessous.

## 3. Règles sur les exceptions

Une exception doit être justifiée par écrit, limitée à l'occurrence concernée et relue en pull request.

| Exception | Portée | Justification |
|---|---|---|
| Routes `permitAll` de `customer-service` | une ligne (`nosemgrep`) | routes internes appelées par `ebank-service` sans jeton ; risque résiduel accepté dans cet environnement de laboratoire, à remplacer par un jeton de service |
| Appels `urllib` de `scripts/test-telegram.py` | quatre lignes (`nosemgrep`) | faux positifs : l'adresse est une constante locale |
| Appels `urllib` de `scripts/ci/vulns.py` | deux lignes (`nosemgrep`) | faux positifs : hôtes constants (CISA, FIRST), seuls des numéros CVE sont envoyés |
| Mots de passe des comptes de démonstration | valeurs exactes, dans le realm uniquement (`.gitleaks.toml`) | données fictives publiées dans le README |
| Lectures de variables d'environnement | motifs exacts `?lancer` et `os.environ[` (`.gitleaks.toml`) | faux positifs : syntaxe Compose `${VARIABLE:?lancer …}` et code Python, aucune valeur |
| Libellés du thème Keycloak | dossier `messages` du thème (`.gitleaks.toml`) | faux positifs : texte traduit (« Mot de passe ») |
| Anciens secrets du commit d'import | empreintes exactes (`.gitleaksignore`) | valeurs de démonstration remplacées, plus acceptées par l'application |

## 4. Gestion des secrets

- `./scripts/init-env.sh` génère des valeurs aléatoires dans `.env`, ignoré par Git.
- Les services, Docker Compose et l'import du realm Keycloak lisent ces variables.
- En CI, le fichier est généré à la volée : aucun secret n'est stocké dans le dépôt ni dans les workflows.
- En production, ces variables viendraient d'un coffre (GitHub Actions Secrets pour le pipeline,
  HashiCorp Vault ou équivalent pour l'exécution).

## 5. Branches de laboratoire

Les branches `lab/**` servent à vérifier les portes avec des défauts volontaires et des secrets fictifs.
Elles ne sont jamais fusionnées et ne publient aucune image. Gitleaks n'analyse que l'historique de la
branche en cours, pour qu'un secret fictif de laboratoire ne bloque pas les autres branches.
