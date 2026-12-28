#!/usr/bin/env bash
# SBOM CycloneDX (Syft) de chaque service et du front, puis analyse des vulnérabilités de ces SBOM.
# usage : sbom.sh <dossier des rapports>  (après construire-jars.sh)
set -euo pipefail
mkdir -p "$1/sbom" "$1/sbom-vulns"
for jar in "$1"/jars/*.jar; do
  s=$(basename "$jar" .jar)
  syft scan "file:$jar" -q --source-name "$s" --source-version "${GITHUB_SHA:-local}" -o cyclonedx-json="$1/sbom/$s.cdx.json"
done
syft scan dir:angular-front -q --source-name front --source-version "${GITHUB_SHA:-local}" -o cyclonedx-json="$1/sbom/front.cdx.json"
for f in "$1"/sbom/*.cdx.json; do
  trivy sbom --quiet --format json --output "$1/sbom-vulns/$(basename "$f" .cdx.json).json" "$f"
done
python3 scripts/ci/sbom_resume.py "$1"
