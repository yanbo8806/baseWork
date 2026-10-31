FROM eclipse-temurin:17-jre@sha256:4faa9eaf440514dd4f7ef71fecb92526e13679aea039bed5d2fc98e885c60dee
WORKDIR /work
COPY app/yudao/yudao-server/target/yudao-server.jar /work/app.jar
COPY deploy/application-work.yaml /work/deploy/application-work.yaml
ENV TZ=Asia/Shanghai
EXPOSE 48080
ENTRYPOINT ["java", "-Xms512m", "-Xmx2048m", "-Dfile.encoding=UTF-8", "-jar", "/work/app.jar", "--spring.profiles.active=local,work", "--spring.config.additional-location=file:/work/deploy/"]
