FROM node:24-bookworm-slim
WORKDIR /srv/campus
# index.html and its versioned assets are read-only bind mounts in Compose.
RUN mkdir -p /srv/assets-v5
COPY --chown=node:node package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts --no-audit --no-fund
COPY --chown=node:node server.js ./
ENV NODE_ENV=production HOST=0.0.0.0 PORT=8787 INDEX_FILE=/srv/index.html
USER node
EXPOSE 8787
CMD ["node", "server.js"]
