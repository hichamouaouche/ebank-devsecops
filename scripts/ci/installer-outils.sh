#!/usr/bin/env bash
# Installe Trivy et Syft. Les empreintes SHA-256 attendues sont écrites ici, dans le dépôt :
# un binaire remplacé sur le serveur de publication est refusé.
# Trivy a subi une compromission de sa chaîne de publication en mars 2026 (GHSA-69fq-xp46-6x23).
set -euo pipefail
TRIVY_VERSION=0.77.0
TRIVY_SHA256=c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6
SYFT_VERSION=1.58.0
SYFT_SHA256=8bf6b1b9f1cd0b9eaca595f8f4b45f5d2815850a5b0f78d31fac0023772d24e8
dest="${1:?dossier de destination}"
cd "$dest"
curl -sSfLo trivy.tar.gz "https://github.com/aquasecurity/trivy/releases/download/v$TRIVY_VERSION/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz"
curl -sSfLo syft.tar.gz "https://github.com/anchore/syft/releases/download/v$SYFT_VERSION/syft_${SYFT_VERSION}_linux_amd64.tar.gz"
printf '%s  trivy.tar.gz\n%s  syft.tar.gz\n' "$TRIVY_SHA256" "$SYFT_SHA256" | sha256sum --check -
tar -xzf trivy.tar.gz trivy
tar -xzf syft.tar.gz syft
