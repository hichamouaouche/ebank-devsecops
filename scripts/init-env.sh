#!/bin/bash
# Crée le fichier .env (ignoré par Git) avec des secrets aléatoires, s'il n'existe pas encore.
cd "$(dirname "$0")/.." || exit 1
[ -f .env ] && exit 0
umask 077
for name in DB_PASSWORD KEYCLOAK_ADMIN_PASSWORD BOT_CLIENT_SECRET KEYCLOAK_ONBOARDING_SECRET; do
  echo "$name=$(od -An -N24 -tx1 /dev/urandom | tr -d ' \n')"
done > .env
echo ".env créé"
