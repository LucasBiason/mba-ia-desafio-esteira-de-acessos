FROM node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS dependencies
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

FROM dependencies AS source
COPY index.html tsconfig.json vite.config.ts eslint.config.js ./
COPY src ./src
COPY tests ./tests
COPY --chmod=755 entrypoint.sh /usr/local/bin/nimbus-ui
ENTRYPOINT ["/usr/local/bin/nimbus-ui"]

FROM source AS checks
CMD ["gates"]

FROM source AS build
RUN npm run build

FROM nginxinc/nginx-unprivileged:stable-alpine@sha256:f5116ed4606f3eb015dd4a8e28cb9b351476dc0ad4bc6e9f93b19cec130cdf03 AS runtime
COPY nginx.conf.template /etc/nginx/nimbus.conf.template
COPY --chown=101:101 nginx.conf.template /etc/nginx/conf.d/default.conf
COPY --chmod=755 entrypoint.sh /usr/local/bin/nimbus-ui
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=3s --retries=10 CMD wget -q -O /dev/null "http://127.0.0.1:${NIMBUS_PORT:-8080}/livez" || exit 1
ENTRYPOINT ["/usr/local/bin/nimbus-ui"]
CMD ["prod"]
