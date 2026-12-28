# Front Angular : compilation Node puis service statique Nginx.
FROM node:24-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f AS build
WORKDIR /src
COPY angular-front/package*.json ./
RUN npm ci --no-audit --no-fund
COPY angular-front/ ./
RUN npx ng build

# Variante sans privilèges : Nginx tourne avec l'utilisateur 101, pas en root
FROM nginxinc/nginx-unprivileged:1.31-alpine@sha256:b5047b9b76845eac124358373c6852377c52e4b05834a47647e955dd91cb8f1e
USER root
RUN apk upgrade --no-cache
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist/angular-front/browser /usr/share/nginx/html
USER 101
HEALTHCHECK --interval=30s --timeout=3s CMD wget -q --spider http://127.0.0.1:4200/ || exit 1
