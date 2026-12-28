#!/usr/bin/env bash
# Vérifie la provenance de chaque jar avec la CLI GitHub, puis vérifie qu'un jar modifié est refusé.
# usage : verifier-provenance.sh <dossier des jars>   (GITHUB_REPOSITORY et GH_TOKEN définis)
# En local : gh auth login, puis GITHUB_REPOSITORY=hichamouaouche/ebank-devsecops ./scripts/ci/verifier-provenance.sh dist
set -euo pipefail
dossier=${1:?dossier des jars}
workflow="$GITHUB_REPOSITORY/.github/workflows/ci.yml"
mapfile -t jars < <(find "$dossier" -name '*.jar' | sort)
[ "${#jars[@]}" -gt 0 ] || { echo "::error::aucun jar à vérifier"; exit 1; }

verifier() { gh attestation verify "$1" --repo "$GITHUB_REPOSITORY" --signer-workflow "$workflow" "${@:2}"; }

for jar in "${jars[@]}"; do
  verifier "$jar" >/dev/null || { echo "::error title=Provenance::$jar : attestation absente ou invalide"; exit 1; }
  echo "vérifié : $(basename "$jar") sha256=$(sha256sum "$jar" | cut -c1-16)"
done

# Identité attestée du premier jar : dépôt, workflow signataire et commit d'origine
identite=$(verifier "${jars[0]}" --format json --jq \
  '.[0].verificationResult.signature.certificate | "dépôt=\(.sourceRepositoryURI) | workflow=\(.buildSignerURI) | commit=\(.sourceRepositoryDigest) | émetteur=\(.issuer) | runner=\(.runnerEnvironment)"')

# Scénario : un artefact modifié après sa construction (un seul octet ajouté)
modifie="$(mktemp -d)/$(basename "${jars[0]}")"
cp "${jars[0]}" "$modifie"
printf 'x' >> "$modifie"
if verifier "$modifie" >/dev/null 2>&1; then
  echo "::error title=Provenance::un jar modifié a été accepté"
  exit 1
fi
refus=$(verifier "$modifie" 2>&1 | tail -n 3 | tr '\n' ' ' || true)

echo "::notice title=Provenance vérifiée (${#jars[@]} jars)::$identite"
echo "::notice title=Jar modifié refusé::original sha256=$(sha256sum "${jars[0]}" | cut -c1-16) accepté ; modifié sha256=$(sha256sum "$modifie" | cut -c1-16) refusé. $refus"
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  printf '## Provenance\n\n- %s jars vérifiés\n- %s\n- copie modifiée d'"'"'un octet : refusée\n' "${#jars[@]}" "$identite" >> "$GITHUB_STEP_SUMMARY"
fi
