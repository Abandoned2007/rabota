<template>
  <div>
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </div>
</template>

<script setup lang="ts">
// Глобальная настройка приложения
useHead({
  htmlAttrs: {
    lang: 'ru'
  }
})
</script>
