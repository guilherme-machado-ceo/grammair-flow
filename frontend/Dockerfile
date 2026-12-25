# Exemplo para Vite/React
FROM node:20-alpine
WORKDIR /app
RUN chown node:node /app
# Roda sem root
USER node
COPY --chown=node:node package.json package-lock.json* ./
RUN npm install
COPY --chown=node:node . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host"]
