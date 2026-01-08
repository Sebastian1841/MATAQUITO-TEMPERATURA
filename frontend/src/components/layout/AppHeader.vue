<template>
  <header class="bg-[#1f2937] border-b border-gray-700 flex justify-between items-center px-4 py-2">
    <div class="flex items-center gap-4">
      <button class="md:hidden text-white text-2xl">☰</button>
      <img src="https://www.gpsenchile.com/wp-content/uploads/2023/06/logowebblanco.png" class="h-12 w-auto" />
    </div>

    <div class="flex items-center">
      <img alt="Logo Empresa" src="@/components/imgs/logo3.png" class="h-12 w-auto object-contain
           scale-125
           -translate-x-8
           origin-center" />
    </div>

  </header>

</template>


<script setup>
defineEmits(['toggle-sidebar'])
</script>
