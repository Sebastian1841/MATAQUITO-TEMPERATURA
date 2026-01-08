# Frontend - Vue 3 + Vite

Aplicacion web para visualizar temperaturas, con graficos y tabla.
Consume la API del backend via `/api`.

## Stack
- Vue 3 + Vite
- Tailwind CSS
- Chart.js
- Axios

## Librerias y uso en el proyecto
- `vue`: framework principal de la UI.
- `vite`: bundler y servidor de desarrollo.
- `@vitejs/plugin-vue`: soporte de SFCs (`.vue`).
- `tailwindcss` y `@tailwindcss/vite`: estilos utility-first.
- `chart.js`: graficos de temperaturas.
- `axios`: cliente HTTP para llamar a `/api`.

## Estructura y modulos
```
frontend/
  src/
    api/
      temperatureApi.js
    views/
      TemperaturasView.vue
    components/
      TemperaturasUi/
        MultiPatenteSelect.vue
        TemperatureTable.vue
        TemperatureCharts.vue
```

### Diagrama de modulos
```
TemperaturasView.vue
  -> api/temperatureApi.js (axios)
  -> components/TemperaturasUi/*
  -> /api/* (backend)
```

### Flujo de datos (resumen)
```
UI -> axios -> /api -> backend -> respuesta -> tabla/graficos
UI -> /api/reports/temperatures/view -> nueva pestana con reporte
```

## Requisitos
- Node.js 18+ (recomendado)

## Instalacion
```
npm install
```

## Desarrollo
```
npm run dev
```
Servidor en `http://localhost:5173`.

Nota: en Docker se usa Nginx para proxear `/api` al backend. Si corres el
frontend en modo dev, necesitas un proxy equivalente o servir el frontend y el
backend bajo el mismo host.

## Build
```
npm run build
npm run preview
```

## Docker
Desde la raiz del repo:
```
docker compose up --build
```
