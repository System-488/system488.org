# Builds the site and runs the Node server, which serves both the prerendered
# pages and any on-demand routes.

FROM node:26-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM deps AS builder
COPY . .
# src/generated is imported before the image is built: see scripts/deploy.sh
RUN npm run build:site

FROM deps AS prod-deps
RUN npm prune --omit=dev

FROM node:26-alpine
WORKDIR /app
ENV NODE_ENV=production HOST=0.0.0.0 PORT=4321
COPY package.json ./
COPY --from=prod-deps /app/node_modules ./node_modules
COPY --from=builder /app/dist ./dist
USER node
EXPOSE 4321
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:4321/health || exit 1
CMD ["node", "./dist/server/entry.mjs"]
