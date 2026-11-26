FROM maven:3.9-eclipse-temurin-21
WORKDIR /build
COPY pom.xml .
COPY src ./src
RUN mvn -q package -DskipTests
EXPOSE 8080
CMD ["java", "-jar", "/build/target/app.jar"]
