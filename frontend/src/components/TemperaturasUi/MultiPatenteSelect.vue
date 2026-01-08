<template>
  <div class="relative w-full select-none" ref="wrapper">

    <!-- LABEL -->
    <label class="block text-sm font-semibold text-gray-700 mb-1">
      Patentes
    </label>

    <!-- CAMPO -->
    <button
      @click="toggle"
      class="w-full h-[44px] bg-white rounded-xl px-3 shadow-sm
             hover:bg-[#102372]/6 transition cursor-pointer
             flex items-center justify-between
             overflow-hidden"
    >

      <div class="flex items-center w-full gap-3 min-w-0">

        <!-- CONTADOR -->
        <span class="text-xs text-gray-500 whitespace-nowrap flex-none">
          Seleccionadas:
          <span class="font-semibold text-[#102372]">
            {{ modelValue.length }}
          </span>
        </span>

        <!-- SCROLL REAL -->
        <div
          class="flex-1 min-w-0 max-w-full
                 overflow-x-auto whitespace-nowrap flex gap-2 pr-2 scroll-area"
        >
          <span
            v-if="!modelValue.length"
            class="text-gray-400 text-sm select-none"
          >
            Buscar patente...
          </span>

          <span
            v-for="p in modelValue"
            :key="p.user_id"
            class="bg-[#102372] text-white text-xs px-3 py-1
                   rounded-lg shadow-sm whitespace-nowrap
                   cursor-default"
          >
            {{ p.surname }}
          </span>
        </div>
      </div>

      <span class="text-gray-500 pl-2 flex-none">▾</span>
    </button>


    <!-- DROPDOWN -->
    <transition name="fadeDown">
      <div
        v-if="open"
        ref="dropdown"
        class="absolute z-30 mt-2 w-full bg-white rounded-2xl
               shadow-[0_12px_35px_rgba(0,0,0,0.12)]"
        style="top: calc(100% + 6px); left: 0;"
      >
        <!-- BUSCADOR -->
        <div class="p-3 pb-2">
          <input
            v-model="search"
            placeholder="Filtrar patentes..."
            class="w-full h-[36px] text-sm px-3 rounded-lg
                   border border-gray-200 focus:ring-2 focus:ring-[#102372]
                   outline-none"
          />
        </div>

        <!-- LISTA -->
        <div class="max-h-56 overflow-y-auto">
          <div
            v-for="p in filtered"
            :key="p.user_id"
            class="px-4 py-2 flex justify-between items-center
                   cursor-pointer text-sm
                   hover:bg-[#102372]/10 transition"
            @click="toggleSelect(p)"
          >
            <span class="text-gray-800">
              {{ p.surname }}
            </span>

            <span
              v-if="isSelected(p)"
              class="text-[#102372] font-bold text-lg"
            >
              ✔
            </span>
          </div>

          <div
            v-if="!filtered.length"
            class="px-4 py-3 text-sm text-gray-400"
          >
            No se encontraron resultados
          </div>
        </div>

        <!-- FOOTER -->
        <div
          class="px-4 py-2 bg-[#102372]/10
                 rounded-b-2xl flex justify-between items-center"
        >
          <button
            class="text-sm text-red-600 hover:text-red-700 cursor-pointer font-medium"
            @click="clear"
          >
            Limpiar
          </button>

          <button
            class="px-4 py-1 text-sm rounded-lg text-white
                   bg-[#102372] hover:bg-[#0b1a55]
                   shadow-sm cursor-pointer"
            @click="apply"
          >
            Aceptar
          </button>
        </div>
      </div>
    </transition>

  </div>
</template>


<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue"

const props = defineProps({
  patentes: Array,
  modelValue: Array
})

const emit = defineEmits(["update:modelValue"])

const wrapper = ref(null)
const open = ref(false)
const search = ref("")
const temp = ref([])

const toggle = () => {
  temp.value = [...props.modelValue]
  open.value = !open.value
}

const onClickOutside = e => {
  if (wrapper.value && !wrapper.value.contains(e.target)) {
    open.value = false
  }
}

onMounted(() => document.addEventListener("mousedown", onClickOutside))
onBeforeUnmount(() => document.removeEventListener("mousedown", onClickOutside))

const filtered = computed(() =>
  props.patentes.filter(p =>
    p.surname.toLowerCase().includes(search.value.toLowerCase())
  )
)

const isSelected = p =>
  temp.value.some(x => x.user_id === p.user_id)

const toggleSelect = p => {
  if (isSelected(p)) {
    temp.value = temp.value.filter(x => x.user_id !== p.user_id)
  } else {
    temp.value.push(p)
  }
}

const clear = () => {
  temp.value = []
  emit("update:modelValue", [])
}

const apply = () => {
  emit("update:modelValue", [...temp.value])
  open.value = false
}
</script>


<style scoped>
.fadeDown-enter-active,
.fadeDown-leave-active {
  transition: all .18s ease;
}

.fadeDown-enter-from,
.fadeDown-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* ===== Scroll horizontal elegante ===== */
.scroll-area {
  scrollbar-width: thin;        /* Firefox */
  scrollbar-color: #7a90d6 transparent;
}

.scroll-area::-webkit-scrollbar {
  height: 6px;
}

.scroll-area::-webkit-scrollbar-thumb {
  background: #7a90d6;
  border-radius: 50px;
}

.scroll-area::-webkit-scrollbar-track {
  background: transparent;
}
</style>
