# Step 1: turn the source code into plain files for the browser.
FROM node:26-slim AS build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend .
RUN npm run build

# Step 2: keep only those files, and a small web server that runs without administrator rights.
FROM nginxinc/nginx-unprivileged:1.31-alpine
COPY infrastructure/docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY infrastructure/docker/security-headers.conf /etc/nginx/security-headers.conf
COPY --from=build /frontend/dist /usr/share/nginx/html
EXPOSE 8080
