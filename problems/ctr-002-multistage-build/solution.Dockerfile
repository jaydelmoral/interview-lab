FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /build
COPY pom.xml .
COPY src ./src
RUN mvn -q package -DskipTests

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /build/target/app.jar /app/app.jar
RUN useradd --system --uid 10001 app
USER app
EXPOSE 8080
CMD ["java", "-jar", "/app/app.jar"]
