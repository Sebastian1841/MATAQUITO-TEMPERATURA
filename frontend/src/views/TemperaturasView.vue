<template>
  <div class="bg-white flex flex-col h-[calc(100vh-64px)]">
    <div class="flex-1 min-h-0">

      <div class="grid grid-cols-1 lg:grid-cols-[72%_28%] h-full min-h-0">

        <!-- IZQUIERDA -->
        <div class="flex flex-col border-r min-h-0 overflow-y-auto">

          <!-- FILTROS -->
          <div class="px-6 pb-4 pt-8 flex-none">
            <div class="grid grid-cols-1
             md:grid-cols-[minmax(0,1fr)_auto_auto_auto_auto]
             gap-4 items-end">

              <!-- PATENTES -->
              <div class="flex flex-col h-[70px] justify-end w-full min-w-0">
                <MultiPatenteSelect :patentes="patentes" v-model="selectedPatentes" class="w-full cursor-pointer" />
              </div>

              <!-- FECHAS -->
              <div class="relative flex flex-col h-[70px] justify-end">
                <label class="block text-sm font-semibold text-gray-700 mb-1">
                  Fechas
                </label>

                <button
                  ref="dateBtn"
                  @click="toggleDates"
                  class="px-4 h-[42px] flex items-center justify-between gap-2
                 border border-gray-300 rounded-xl bg-white shadow-sm
                 hover:bg-gray-100 transition text-sm font-medium cursor-pointer">
                  <span class="truncate">
                    {{ fromDate && toDate ? `${fromDate} → ${toDate}` : "Seleccionar rango de fechas" }}
                  </span>
                  <span class="text-gray-500">▾</span>
                </button>

                <transition name="fadeDown">
                  <div
                    v-if="showDates"
                    ref="dateDropdown"
                    class="absolute z-20 w-[220px] bg-white rounded-xl shadow-lg border border-gray-200"
                    style="top: calc(100% + 6px); left: 0;"
                  >
                    <div class="p-3 space-y-3">
                      <div>
                        <label class="text-[11px] font-semibold text-gray-600">
                          Desde
                        </label>
                        <input
                          type="date"
                          class="w-full border border-gray-300 rounded-lg px-2 h-[34px]
                           text-sm text-gray-800 focus:ring-2 focus:ring-[#102372] cursor-pointer"
                          :value="fromDate"
                          @input="fromDate = $event.target.value"
                        />
                      </div>

                      <div>
                        <label class="text-[11px] font-semibold text-gray-600">
                          Hasta
                        </label>
                        <input
                          type="date"
                          class="w-full border border-gray-300 rounded-lg px-2 h-[34px]
                           text-sm text-gray-800 focus:ring-2 focus:ring-[#102372] cursor-pointer"
                          :value="toDate"
                          @input="toDate = $event.target.value"
                        />
                      </div>
                    </div>

                    <div class="px-3 py-2 border-t bg-gray-50 rounded-b-xl flex justify-end">
                      <button
                        class="px-3 py-1 text-sm bg-[#102372] text-white rounded-lg
                       hover:bg-[#0b1a55] transition cursor-pointer"
                        @click="showDates = false"
                      >
                        Aplicar
                      </button>
                    </div>
                  </div>
                </transition>
              </div>

              <!-- CONSULTAR -->
              <div class="flex h-[70px] items-end">
                <button
                  @click="buscar"
                  :disabled="loading"
                  class="px-6 h-[42px] flex items-center justify-center gap-2
                   bg-[#102372] text-white rounded-xl
                   hover:bg-[#0b1a55] transition font-medium shadow-sm cursor-pointer
                   disabled:opacity-60 disabled:cursor-not-allowed"
                >
                  <template v-if="!loading">
                    Consultar
                  </template>

                  <template v-else>
                    <span class="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                    Cargando...
                  </template>
                </button>
              </div>

              <!-- INFORME -->
              <div class="flex h-[70px] items-end">
                <button
                  @click="verInforme"
                  :disabled="loading"
                  class="px-6 h-[42px] flex items-center justify-center
                 border border-[#102372] text-[#102372]
                 rounded-xl hover:bg-[#102372] hover:text-white
                 transition font-medium shadow-sm cursor-pointer
                 disabled:opacity-60 disabled:cursor-not-allowed"
                >
                  Ver informe
                </button>
              </div>

              <!-- LIMPIAR -->
              <div class="flex h-[70px] items-end">
                <button
                  @click="limpiarFiltros"
                  class="px-6 h-[42px] flex items-center justify-center
                   border border-gray-300 text-gray-700
                   rounded-xl hover:bg-gray-100
                   transition font-medium shadow-sm cursor-pointer"
                >
                  Limpiar filtros
                </button>
              </div>

            </div>
          </div>

          <!-- TABLA -->
          <div class="p-6 pt-0 flex-1">
            <TemperatureTable
              :data="resultados"
              :showDevice="selectedPatentes.length > 1"
              :loading="loading"
            />
          </div>

        </div>

        <!-- DERECHA -->
        <div class="flex flex-col min-h-0 overflow-y-auto">
          <div class="p-6 flex-1 overflow-y-auto">
            <TemperatureCharts :data="resultados" :loading="loading" />
          </div>
        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from "vue"
import { getPatentes, getTemperaturas } from "../api/temperatureApi"

import MultiPatenteSelect from "../components/TemperaturasUi/MultiPatenteSelect.vue"
import TemperatureTable from "../components/TemperaturasUi/TemperatureTable.vue"
import TemperatureCharts from "../components/TemperaturasUi/TemperatureCharts.vue"

const patentes = ref([])
const selectedPatentes = ref([])

const fromDate = ref("")
const toDate = ref("")

const showDates = ref(false)
const dateBtn = ref(null)
const dateDropdown = ref(null)

const resultados = ref([])
const loading = ref(false)

const handleClickOutside = e => {
  if (!dateBtn.value || !dateDropdown.value) return
  if (!dateBtn.value.contains(e.target) && !dateDropdown.value.contains(e.target)) {
    showDates.value = false
  }
}

const toggleDates = () => showDates.value = !showDates.value

onMounted(async () => {
  patentes.value = await getPatentes()
  document.addEventListener("mousedown", handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener("mousedown", handleClickOutside)
})

const buscar = async () => {
  if (!selectedPatentes.value.length || !fromDate.value || !toDate.value) return

  loading.value = true
  try {
    const responses = await Promise.all(
      selectedPatentes.value.map(p =>
        getTemperaturas(p.user_id, fromDate.value, toDate.value)
          .then(data =>
            data.map(row => ({
              ...row,
              dispositivo: p.surname
            }))
          )
      )
    )

    resultados.value = responses.flat()
  } finally {
    loading.value = false
  }
}

const verInforme = () => {
  if (!selectedPatentes.value.length || !fromDate.value || !toDate.value) {
    alert("Debes seleccionar al menos una patente y un rango de fechas.")
    return
  }

  const params = new URLSearchParams()
  selectedPatentes.value.forEach(p => params.append("user_ids", p.user_id))
  params.append("from_date", fromDate.value)
  params.append("to_date", toDate.value)

  window.open(`/api/reports/temperatures/view?${params.toString()}`, "_blank")
}

const limpiarFiltros = () => {
  selectedPatentes.value = []
  fromDate.value = ""
  toDate.value = ""
  resultados.value = []
  showDates.value = false
}
</script>

<style scoped>
.fadeDown-enter-active,
.fadeDown-leave-active {
  transition: all .16s ease;
}

.fadeDown-enter-from,
.fadeDown-leave-to {
  opacity: 0;
  transform: translateY(-5px);
}
</style>
