<template>
  <div class="bg-white text-gray-900 h-screen overflow-hidden flex flex-col">

    <!-- HEADER FIJO -->
    <div class="flex-none sticky top-0 z-50 shadow-sm bg-white">
      <AppHeader @toggle-sidebar="() => {}" />
    </div>

    <!-- CONTENIDO SIN SCROLL -->
    <main class="flex-1 min-h-0 overflow-hidden">
      <div class="h-full">
        <TemperaturasView />
      </div>
    </main>

  </div>
</template>

<script setup>
import AppHeader from "@/components/layout/AppHeader.vue"
import TemperaturasView from "@/views/TemperaturasView.vue"
</script>
