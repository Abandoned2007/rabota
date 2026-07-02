<template>
  <NuxtLink :to="service.link" class="bg-white p-6 rounded-lg shadow hover:shadow-lg transition group">
    <div class="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4 group-hover:bg-primary-200 transition">
      <Icon :name="`heroicons:${service.icon}`" class="w-6 h-6 text-primary-600" />
    </div>
    <h3 class="text-xl font-bold mb-2">{{ service.title }}</h3>
    <p class="text-gray-600 mb-4">{{ service.description }}</p>
    <span class="text-primary-600 font-semibold group-hover:text-primary-700">
      Подробнее →
    </span>
  </NuxtLink>
</template>

<script setup lang="ts">
defineProps<{
  service: {
    id: number
    title: string
    description: string
    icon: string
    link: string
  }
}>()
</script>
