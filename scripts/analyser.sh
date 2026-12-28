#!/usr/bin/env bash
# Rejoue sur un poste Linux x86_64 les contrôles de la CI, avec les mêmes versions et les mêmes portes.
#
# usage : scripts/analyser.sh [--images]
#   sans option : Semgrep, Gitleaks, dépendances, SBOM et configuration Docker
#   --images    : construit aussi les 9 images et les analyse (plus long)
#
# Prérequis : JDK 21, Maven, Python 3 avec venv, curl ; Docker pour --images.
# Les outils sont téléchargés une seule fois dans ~/.cache/ebank-outils, les rapports vont dans target/securite.
# Le script continue après une porte fermée, puis échoue à la fin s'il y en a au moins une.
set -euo pipefail
cd "$(dirname "$0")/.."

SEMGREP_VERSION=1.190.0
GITLEAKS_VERSION=8.30.1
outils="${OUTILS:-$HOME/.cache/ebank-outils}"
out=target/securite
export GITHUB_SHA="${GITHUB_SHA:-$(git rev-parse HEAD)}"
export PYTHONDONTWRITEBYTECODE=1
rm -rf "$out"
mkdir -p "$out" "$outils"

echo "== Installation des outils (versions fixées) =="
if [ ! -x "$outils/trivy" ] || [ ! -x "$outils/syft" ]; then
  scripts/ci/installer-outils.sh "$outils"
fi
if [ ! -x "$outils/gitleaks" ]; then
  (
    cd "$outils"
    base=https://github.com/gitleaks/gitleaks/releases/download/v$GITLEAKS_VERSION
    curl -sSfLO $base/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz
    curl -sSfLO $base/gitleaks_${GITLEAKS_VERSION}_checksums.txt
    sha256sum --check --ignore-missing gitleaks_${GITLEAKS_VERSION}_checksums.txt
    tar -xzf gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz gitleaks
  )
fi
if [ ! -x "$outils/semgrep/bin/semgrep" ]; then
  python3 -m venv "$outils/semgrep"
  "$outils/semgrep/bin/pip" install --quiet "semgrep==$SEMGREP_VERSION"
fi
export PATH="$outils:$outils/semgrep/bin:$PATH"

fermees=()
porte() { # porte <nom> <commande...>
  local nom=$1
  shift
  "$@" || fermees+=("$nom")
}

echo "== SAST (Semgrep) =="
semgrep scan --metrics=off \
  --config p/default --config p/java --config p/typescript \
  --config p/dockerfile --config p/docker-compose --config p/github-actions \
  --config .semgrep/ebank.yml \
  --json-output="$out/semgrep.json" --sarif-output="$out/semgrep.sarif"
python3 scripts/ci/resume.py semgrep "$out/semgrep.json"
porte SAST python3 scripts/ci/porte.py semgrep "$out/semgrep.json"

echo "== Secrets (Gitleaks) =="
gitleaks git --log-opts="--full-history HEAD" \
  --redact --report-format json --report-path "$out/gitleaks.json" --exit-code 0 .
python3 scripts/ci/resume.py gitleaks "$out/gitleaks.json"
porte Secrets python3 scripts/ci/porte.py gitleaks "$out/gitleaks.json"

echo "== Dépendances et SBOM (Trivy, Syft) =="
scripts/ci/construire-jars.sh "$out"
scripts/ci/sbom.sh "$out"
trivy rootfs --quiet --scanners vuln --format json --output "$out/deps-java.json" "$out/jars"
trivy fs --quiet --scanners vuln --format json --output "$out/deps-npm.json" angular-front
trivy config --quiet --format json --output "$out/config.json" docker
porte Dépendances python3 scripts/ci/vulns.py "$out" --bloquer

if [ "${1:-}" = "--images" ]; then
  echo "== Images Docker (Trivy) =="
  for jar in "$out"/jars/*.jar front; do
    s=$(basename "$jar" .jar)
    if [ "$s" = front ]; then fichier=docker/front.Dockerfile; else fichier=docker/service.Dockerfile; fi
    docker build --quiet -f "$fichier" --build-arg SERVICE="$s" -t "ebank/$s" .
    mkdir -p "$out/images/$s"
    trivy image --quiet --scanners vuln --format json --output "$out/images/$s/image-$s.json" "ebank/$s"
    porte "Image $s" python3 scripts/ci/vulns.py "$out/images/$s" --images --bloquer
  done
fi

echo
echo "Rapports : $out"
if [ ${#fermees[@]} -gt 0 ]; then
  printf 'Porte fermée : %s\n' "${fermees[@]}"
  exit 1
fi
echo "Toutes les portes sont ouvertes."
