<template>
  <NuxtLink :to="`/projects/${project.id}`" class="bg-white rounded-lg shadow hover:shadow-lg transition overflow-hidden group">
    <div class="relative h-48 bg-gray-200 overflow-hidden">
      <img 
        v-if="project.image" 
        :src="project.image" 
        :alt="project.title"
        class="w-full h-full object-cover group-hover:scale-105 transition duration-300"
      />
      <div v-else class="w-full h-full flex items-center justify-center">
        <Icon name="heroicons:building-office" class="w-16 h-16 text-gray-400" />
      </div>
    </div>
    <div class="p-6">
      <h3 class="text-xl font-bold mb-2 group-hover:text-primary-600 transition">{{ project.title }}</h3>
      <p class="text-gray-600 mb-3">{{ project.client }}</p>
      <div class="flex items-center justify-between">
        <span class="text-sm text-gray-500">Мощность: {{ project.power }}</span>
        <span class="text-primary-600 font-semibold group-hover:text-primary-700">
          Подробнее →
        </span>
      </div>
    </div>
  </NuxtLink>
</template>

<script setup lang="ts">
defineProps<{
  project: {
    id: number
    title: string
    client: string
    power: string
    image?: string
  }
}>()
</script>
