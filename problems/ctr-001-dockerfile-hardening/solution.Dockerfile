FROM eclipse-temurin:21-jre
WORKDIR /app
COPY target/app.jar /app/app.jar
RUN useradd --system --uid 10001 app
USER app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://localhost:8080/health || exit 1
CMD ["java", "-jar", "/app/app.jar"]
