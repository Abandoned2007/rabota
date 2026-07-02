<template>
  <div class="min-h-screen flex flex-col">
    <!-- Header -->
    <header class="bg-white shadow-sm sticky top-0 z-50">
      <div class="container mx-auto px-4">
        <div class="flex items-center justify-between h-16">
          <!-- Logo -->
          <NuxtLink to="/" class="flex items-center space-x-2">
            <div class="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
              <span class="text-white font-bold text-xl">Э</span>
            </div>
            <span class="text-xl font-bold text-gray-900">ЭлектроЩит</span>
          </NuxtLink>

          <!-- Navigation -->
          <nav class="hidden md:flex items-center space-x-8">
            <NuxtLink to="/catalog" class="text-gray-700 hover:text-primary-600 transition">
              Каталог
            </NuxtLink>
            <NuxtLink to="/calculator" class="text-gray-700 hover:text-primary-600 transition">
              Калькулятор
            </NuxtLink>
            <NuxtLink to="/services" class="text-gray-700 hover:text-primary-600 transition">
              Услуги
            </NuxtLink>
            <NuxtLink to="/projects" class="text-gray-700 hover:text-primary-600 transition">
              Проекты
            </NuxtLink>
            <NuxtLink to="/blog" class="text-gray-700 hover:text-primary-600 transition">
              Блог
            </NuxtLink>
            <NuxtLink to="/contacts" class="text-gray-700 hover:text-primary-600 transition">
              Контакты
            </NuxtLink>
          </nav>

          <!-- Actions -->
          <div class="flex items-center space-x-4">
            <NuxtLink to="/dashboard" class="text-gray-700 hover:text-primary-600 transition">
              <Icon name="heroicons:user" class="w-6 h-6" />
            </NuxtLink>
            <NuxtLink to="/cart" class="relative text-gray-700 hover:text-primary-600 transition">
              <Icon name="heroicons:shopping-cart" class="w-6 h-6" />
              <span v-if="cartStore.itemsCount > 0" class="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                {{ cartStore.itemsCount }}
              </span>
            </NuxtLink>
            <button class="md:hidden text-gray-700" @click="mobileMenuOpen = !mobileMenuOpen">
              <Icon name="heroicons:bars-3" class="w-6 h-6" />
            </button>
          </div>
        </div>
      </div>

      <!-- Mobile menu -->
      <div v-if="mobileMenuOpen" class="md:hidden bg-white border-t">
        <nav class="container mx-auto px-4 py-4 space-y-4">
          <NuxtLink to="/catalog" class="block text-gray-700 hover:text-primary-600" @click="mobileMenuOpen = false">
            Каталог
          </NuxtLink>
          <NuxtLink to="/calculator" class="block text-gray-700 hover:text-primary-600" @click="mobileMenuOpen = false">
            Калькулятор
          </NuxtLink>
          <NuxtLink to="/services" class="block text-gray-700 hover:text-primary-600" @click="mobileMenuOpen = false">
            Услуги
          </NuxtLink>
          <NuxtLink to="/projects" class="block text-gray-700 hover:text-primary-600" @click="mobileMenuOpen = false">
            Проекты
          </NuxtLink>
          <NuxtLink to="/blog" class="block text-gray-700 hover:text-primary-600" @click="mobileMenuOpen = false">
            Блог
          </NuxtLink>
          <NuxtLink to="/contacts" class="block text-gray-700 hover:text-primary-600" @click="mobileMenuOpen = false">
            Контакты
          </NuxtLink>
        </nav>
      </div>
    </header>

    <!-- Main content -->
    <main class="flex-grow">
      <slot />
    </main>

    <!-- Footer -->
    <footer class="bg-gray-900 text-white">
      <div class="container mx-auto px-4 py-12">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-8">
          <!-- Company info -->
          <div>
            <h3 class="text-lg font-bold mb-4">ЭлектроЩит</h3>
            <p class="text-gray-400 text-sm">
              Профессиональный электромонтаж, проектирование и сборка щитового оборудования
            </p>
          </div>

          <!-- Quick links -->
          <div>
            <h3 class="text-lg font-bold mb-4">Навигация</h3>
            <ul class="space-y-2 text-sm">
              <li><NuxtLink to="/catalog" class="text-gray-400 hover:text-white transition">Каталог</NuxtLink></li>
              <li><NuxtLink to="/services" class="text-gray-400 hover:text-white transition">Услуги</NuxtLink></li>
              <li><NuxtLink to="/projects" class="text-gray-400 hover:text-white transition">Проекты</NuxtLink></li>
              <li><NuxtLink to="/blog" class="text-gray-400 hover:text-white transition">Блог</NuxtLink></li>
            </ul>
          </div>

          <!-- Services -->
          <div>
            <h3 class="text-lg font-bold mb-4">Услуги</h3>
            <ul class="space-y-2 text-sm">
              <li><NuxtLink to="/services/installation" class="text-gray-400 hover:text-white transition">Электромонтаж</NuxtLink></li>
              <li><NuxtLink to="/services/design" class="text-gray-400 hover:text-white transition">Проектирование</NuxtLink></li>
              <li><NuxtLink to="/services/assembly" class="text-gray-400 hover:text-white transition">Сборка шкафов</NuxtLink></li>
              <li><NuxtLink to="/calculator" class="text-gray-400 hover:text-white transition">Калькулятор</NuxtLink></li>
            </ul>
          </div>

          <!-- Contacts -->
          <div>
            <h3 class="text-lg font-bold mb-4">Контакты</h3>
            <ul class="space-y-2 text-sm text-gray-400">
              <li class="flex items-center space-x-2">
                <Icon name="heroicons:phone" class="w-4 h-4" />
                <a href="tel:+78001234567" class="hover:text-white transition">+7 (800) 123-45-67</a>
              </li>
              <li class="flex items-center space-x-2">
                <Icon name="heroicons:envelope" class="w-4 h-4" />
                <a href="mailto:info@electroshield.ru" class="hover:text-white transition">info@electroshield.ru</a>
              </li>
              <li class="flex items-center space-x-2">
                <Icon name="heroicons:map-pin" class="w-4 h-4" />
                <span>г. Москва, ул. Примерная, 123</span>
              </li>
            </ul>
          </div>
        </div>

        <div class="border-t border-gray-800 mt-8 pt-8 text-center text-sm text-gray-400">
          <p>&copy; {{ new Date().getFullYear() }} ЭлектроЩит. Все права защищены.</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { useCartStore } from '~/stores/cart'

const cartStore = useCartStore()
const mobileMenuOpen = ref(false)
</script>
