FROM node:24-bullseye@sha256:25f3016fcdae6b5d65bd9bcb4064b7e4198ec8d49493fa40d73f9b463d04fb15
WORKDIR /app
COPY package.json package-lock.json ./
ADD node_modules.tgz /app/
COPY server.mjs execute.mjs store.mjs scenarios.mjs task-request.mjs verification.mjs runtime.cordis.yml build-core.cjs NOTICE.md ./
COPY scenarios ./scenarios
COPY vendor ./vendor
COPY test ./test
RUN node build-core.cjs
ENV NODE_ENV=production TZ=Asia/Shanghai
CMD ["node","server.mjs"]
