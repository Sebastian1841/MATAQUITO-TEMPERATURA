<template>
  <div class="space-y-4">

    <!-- CONTROLES SUPERIORES -->
    <div
      v-if="data.length"
      class="flex items-center justify-between text-sm text-gray-700 bg-[#eef2ff]
             border border-[#cdd5ff] rounded-xl px-4 py-2 shadow-sm"
    >
      <div class="flex items-center gap-2">
        <span class="text-gray-600">Mostrar</span>

        <select
          v-model.number="pageSize"
          class="border border-[#a5b4fc] rounded-lg px-2 py-1 bg-white
                 focus:outline-none focus:ring-2 focus:ring-[#102372] shadow-sm"
        >
          <option :value="10">10</option>
          <option :value="25">25</option>
          <option :value="50">50</option>
          <option :value="100">100</option>
        </select>

        <span class="text-gray-600">registros</span>
      </div>

      <span class="text-gray-600 font-semibold">
        Total registros:
        <span class="text-[#102372] font-bold">
          {{ sortedData.length }}
        </span>
      </span>
    </div>

    <!-- TABLA -->
    <div
      v-if="paginatedData.length"
      class="border border-gray-200 rounded-2xl shadow-md overflow-hidden"
    >
      <div class="max-h-[60vh] overflow-y-auto scroll-area">
        <table class="w-full bg-white">

          <!-- HEADER -->
          <thead class="text-sm uppercase tracking-wide sticky top-0 z-10">
            <tr class="bg-[#102372] text-white">

              <!-- DISPOSITIVO -->
              <th
                v-if="showDevice"
                class="p-3 text-left font-semibold cursor-pointer select-none group"
                @click="setSort('dispositivo')"
              >
                Dispositivo
                <span class="ml-1 opacity-0 group-hover:opacity-100">
                  {{ sortKey === 'dispositivo'
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '▲' }}
                </span>
              </th>

              <!-- FECHA -->
              <th
                class="p-3 text-left font-semibold cursor-pointer select-none group"
                @click="setSort('fecha_hora')"
              >
                Fecha / Hora
                <span class="ml-1 opacity-0 group-hover:opacity-100">
                  {{ sortKey === 'fecha_hora'
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '▲' }}
                </span>
              </th>

              <!-- TEMPERATURA -->
              <th
                class="p-3 text-left font-semibold cursor-pointer select-none group"
                @click="setSort('temperatura_1')"
              >
                Temperatura
                <span class="ml-1 opacity-0 group-hover:opacity-100">
                  {{ sortKey === 'temperatura_1'
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '▲' }}
                </span>
              </th>

            </tr>
          </thead>

          <!-- BODY -->
          <tbody>
            <tr
              v-for="(r, i) in paginatedData"
              :key="i"
              class="transition select-none even:bg-[#f8fafc] hover:bg-[#e9efff]"
            >
              <td
                v-if="showDevice"
                class="p-3 border-b border-gray-100 font-semibold"
              >
                <span class="px-2 py-1 bg-[#102372] text-white rounded-lg text-xs">
                  {{ r.dispositivo }}
                </span>
              </td>

              <td class="p-3 border-b border-gray-100">
                <span class="px-2 py-1 bg-gray-200 rounded-lg text-xs font-medium">
                  {{ r.fecha_hora }}
                </span>
              </td>

              <td class="p-3 border-b border-gray-100">
                <span
                  class="px-3 py-1 rounded-full text-xs font-semibold shadow-sm"
                  :class="r.temperatura_1 !== null
                    ? 'bg-[#102372]/10 text-[#102372]'
                    : 'bg-gray-200 text-gray-500'"
                >
                  {{ r.temperatura_1 ?? 'Sin dato' }}
                </span>
              </td>
            </tr>
          </tbody>

        </table>
      </div>
    </div>

    <!-- PAGINACIÓN -->
    <div
      v-if="totalPages > 1"
      class="flex justify-center items-center gap-1 mt-2 select-none"
    >
      <button
        class="px-3 py-1 border rounded-lg text-sm bg-white hover:bg-gray-100
               disabled:opacity-40 transition shadow-sm"
        :disabled="currentPage === 1"
        @click="currentPage--"
      >
        «
      </button>

      <button
        v-for="page in visiblePages"
        :key="page"
        @click="currentPage = page"
        class="px-3 py-1 rounded-lg text-sm border transition shadow-sm"
        :class="page === currentPage
          ? 'bg-[#102372] text-white border-[#102372]'
          : 'bg-white text-gray-700 hover:bg-gray-100'"
      >
        {{ page }}
      </button>

      <button
        class="px-3 py-1 border rounded-lg text-sm bg-white hover:bg-gray-100
               disabled:opacity-40 transition shadow-sm"
        :disabled="currentPage === totalPages"
        @click="currentPage++"
      >
        »
      </button>
    </div>

    <!-- SIN DATOS / LOADING -->
    <div
      v-if="!data.length"
      class="text-center py-8 border border-dashed rounded-xl text-gray-500 bg-gray-50
             flex flex-col items-center gap-3"
    >
      <template v-if="loading">
        <span class="w-8 h-8 border-2 border-gray-500 border-t-transparent
                     rounded-full animate-spin"></span>
        <span class="font-medium text-gray-600">Cargando datos...</span>
      </template>

      <template v-else>
        Sin resultados disponibles
      </template>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue"

const props = defineProps({
  data: Array,
  showDevice: Boolean,
  loading: Boolean
})

/* ===== SORT ===== */
const sortKey = ref("fecha_hora")
const sortDirection = ref("asc")

const setSort = key => {
  if (sortKey.value === key) {
    sortDirection.value =
      sortDirection.value === "asc" ? "desc" : "asc"
  } else {
    sortKey.value = key
    sortDirection.value = "asc"
  }
}

/* ===== DATA ORDENADA ===== */
const sortedData = computed(() => {
  return [...props.data].sort((a, b) => {
    let A = a[sortKey.value]
    let B = b[sortKey.value]

    if (sortKey.value === "fecha_hora") {
      A = new Date(A)
      B = new Date(B)
    }

    if (A == null) return 1
    if (B == null) return -1

    const dir = sortDirection.value === "asc" ? 1 : -1
    if (A > B) return 1 * dir
    if (A < B) return -1 * dir
    return 0
  })
})

/* ===== PAGINACIÓN ===== */
const currentPage = ref(1)
const pageSize = ref(10)

const totalPages = computed(() =>
  Math.ceil(sortedData.value.length / pageSize.value)
)

const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return sortedData.value.slice(start, start + pageSize.value)
})

const visiblePages = computed(() => {
  const pages = []
  const maxVisible = 5

  let start = Math.max(1, currentPage.value - 2)
  let end = Math.min(totalPages.value, start + maxVisible - 1)

  if (end - start < maxVisible - 1) {
    start = Math.max(1, end - maxVisible + 1)
  }

  for (let i = start; i <= end; i++) {
    pages.push(i)
  }

  return pages
})

watch(pageSize, () => (currentPage.value = 1))
watch(() => props.data, () => (currentPage.value = 1))
</script>

<style scoped>
.scroll-area::-webkit-scrollbar {
  width: 8px;
}
.scroll-area::-webkit-scrollbar-thumb {
  background: #9aa7d9;
  border-radius: 999px;
}
.scroll-area::-webkit-scrollbar-track {
  background: transparent;
}
</style>
