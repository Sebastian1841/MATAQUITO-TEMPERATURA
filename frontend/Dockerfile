########################################
# STAGE 1: Build (Vue + Vite)
########################################
FROM node:20-alpine AS build

WORKDIR /app

# Dependencias (mejor cache)
COPY package.json package-lock.json* ./
RUN npm ci

# Código fuente
COPY . .

# Build producción
RUN npm run build


########################################
# STAGE 2: Runtime (Nginx)
########################################
FROM nginx:1.27-alpine

LABEL maintainer="Plataforma Temperaturas"
LABEL stage="production"

# Limpia config default
RUN rm /etc/nginx/conf.d/default.conf

# Config Nginx SPA
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copia build final
COPY --from=build /app/dist /usr/share/nginx/html

# Permisos correctos
RUN chown -R nginx:nginx /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
