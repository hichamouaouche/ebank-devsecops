#!/usr/bin/env bash
# Construit les jars et les images puis les analyse avec Trivy. Rien n'est publié.
# usage : mesurer.sh <dossier des sources> <dossier des rapports>  (trivy et syft dans le PATH)
set -euo pipefail
src="$(cd "$1" && pwd)"
mkdir -p "$2/trees" "$2/jars"
out="$(cd "$2" && pwd)"
services="discovery-service customer-service ebank-service credit-service notification-service audit-service gateway-service ebank-bot"
cd "$src"
for s in $services; do
  mvnp() { mvn -B -q -DskipTests -f "$s/pom.xml" package dependency:tree -DoutputFile="$out/trees/$s.txt"; }
  mvnp || { sleep 60; mvnp; }   # Maven Central répond parfois 429
  cp "$s"/target/*.jar "$out/jars/$s.jar"
done
for s in $services; do
  docker build -q -f docker/service.Dockerfile --build-arg SERVICE="$s" -t "ebank/$s:mesure" . >/dev/null
done
docker build -q -f docker/front.Dockerfile -t ebank/front:mesure . >/dev/null

trivy rootfs --quiet --scanners vuln --format json --output "$out/deps-java.json" "$out/jars"
trivy fs --quiet --scanners vuln --format json --output "$out/deps-npm.json" angular-front
for s in $services front; do
  trivy image --quiet --scanners vuln --format json --output "$out/image-$s.json" "ebank/$s:mesure"
  docker image inspect "ebank/$s:mesure" --format "$s {{.Id}} {{.Size}} user={{index .Config \"User\"}}"
done | tee "$out/images.txt"
trivy config --quiet --format json --output "$out/config.json" docker
trivy version --format json > "$out/trivy-version.json"
rm -rf "$out/jars"
