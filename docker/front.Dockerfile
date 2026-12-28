# Front Angular : compilation Node puis service statique Nginx.
FROM node:24-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f AS build
WORKDIR /src
COPY angular-front/package*.json ./
RUN npm ci --no-audit --no-fund
COPY angular-front/ ./
RUN npx ng build

# LABO : ancienne base non corrigée. L'utilisateur non root passe la porte Dockerfile, pas la porte images.
FROM nginx:1.27-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist/angular-front/browser /usr/share/nginx/html
USER 101
