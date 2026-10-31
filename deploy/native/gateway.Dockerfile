FROM eclipse-temurin:17-jre@sha256:4faa9eaf440514dd4f7ef71fecb92526e13679aea039bed5d2fc98e885c60dee
WORKDIR /work
COPY app/yudao/yudao-module-iot/yudao-module-iot-gateway/target/yudao-module-iot-gateway.jar /work/gateway.jar
COPY deploy/native/application-gateway.yaml /work/application-gateway.yaml
ENV TZ=Asia/Shanghai
ENTRYPOINT ["java", "-Xms128m", "-Xmx768m", "-Dfile.encoding=UTF-8", "-jar", "/work/gateway.jar", "--spring.profiles.active=gateway", "--spring.config.additional-location=file:/work/"]
