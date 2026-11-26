FROM openjdk:latest
ENV DB_PASSWORD=changeme
WORKDIR /app
ADD target/app.jar /app/app.jar
EXPOSE 8080
CMD java -jar /app/app.jar
