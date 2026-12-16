# Image for the Next.js frontend, built in three stages.
# Only the last stage ends up in the final image, so build tools and
# node_modules are left behind and the image stays small.

# --- Stage 1: install dependencies ------------------------------------------
FROM node:24-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# --- Stage 2: build the app -------------------------------------------------
FROM node:24-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
# public/ may be missing (git doesn't store empty folders), so make sure it exists
RUN mkdir -p public && npm run build

# --- Stage 3: run it --------------------------------------------------------
FROM node:24-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=3000 \
    HOSTNAME=0.0.0.0

# The standalone build contains only the files the server needs
COPY --from=builder --chown=node:node /app/.next/standalone ./
COPY --from=builder --chown=node:node /app/.next/static ./.next/static
COPY --from=builder --chown=node:node /app/public ./public

# The node image ships with a non-root "node" user
USER node

EXPOSE 3000
CMD ["node", "server.js"]
