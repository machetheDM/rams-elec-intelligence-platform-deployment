# A line that is still maintained. Trivy does not see Node itself in this image, so an
# outdated one raises no alarm: Node 20 ended in April 2026 and stayed here until December.
FROM node:24-alpine AS base
# Prisma's query engine links against OpenSSL, which node:*-alpine doesn't
# ship — without this it falls back to a guessed "openssl-1.1.x" build and
# fails at load with "Error loading shared library libssl.so.1.1".
RUN apk add --no-cache openssl

FROM base AS deps
WORKDIR /app
# Build context is the repo root (not frontend/) so this image can also
# copy in packages/db/prisma/schema.prisma — @prisma/client (imported by
# src/auth.config.ts) ships as an ungenerated stub until `prisma generate`
# runs against that schema; see frontend/package.json's db:generate script.
COPY frontend/package.json ./
RUN npm install

FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY packages/db/prisma ./prisma-schema
COPY frontend/ .
ENV NEXT_TELEMETRY_DISABLED=1
RUN npx prisma generate --schema=./prisma-schema/schema.prisma
RUN npm run build

FROM base AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1

RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# The runtime only runs `node server.js`; it never needs a package manager.
# npm, bundled with the base image, was the source of both CRITICAL findings
# in this image (its vendored cross-spawn and tar). Remove it, with npx and
# corepack, from the stage that ships.
RUN rm -rf /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/corepack \
    /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack

COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs
EXPOSE 3000
ENV PORT=3000
CMD ["node", "server.js"]
