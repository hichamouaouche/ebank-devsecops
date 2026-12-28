#!/usr/bin/env bash
# Construit les jars et les arbres de dépendances Maven (pour distinguer directes et transitives).
# usage : construire-jars.sh <dossier des rapports>
set -euo pipefail
mkdir -p "$1/trees" "$1/jars"
out="$(cd "$1" && pwd)"
for pom in */pom.xml; do
  s=${pom%/pom.xml}
  mvnp() { mvn -B -q -DskipTests -f "$pom" package dependency:tree -DoutputFile="$out/trees/$s.txt"; }
  mvnp || { sleep 60; mvnp; }   # Maven Central répond parfois 429
  cp "$s"/target/*.jar "$out/jars/$s.jar"
done
