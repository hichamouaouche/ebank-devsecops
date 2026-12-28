# Image d'un microservice Java : le jar est produit par Maven (poste local ou CI) puis copié.
# Construction : docker build -f docker/service.Dockerfile --build-arg SERVICE=credit-service -t ebank-credit-service .
# Base officielle limitée au JRE, fixée par empreinte : la même image à chaque construction.
FROM eclipse-temurin:21-jre-alpine-3.24@sha256:5d7689f47d670aca766b9503a70bccc2d73b4eb9221ae8f714ae958313c4ce70
ARG SERVICE
# Correctifs des paquets système publiés depuis la construction de l'image de base
RUN apk upgrade --no-cache && addgroup -S app && adduser -S app -G app
WORKDIR /app
# Le jar reste la propriété de root : le service ne peut pas modifier son propre code
COPY ${SERVICE}/target/*.jar app.jar
USER app
ENTRYPOINT ["java", "-jar", "app.jar"]
