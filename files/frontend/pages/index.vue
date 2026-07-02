<template>
  <div>
    <!-- Hero Section -->
    <section class="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
      <div class="container mx-auto px-4">
        <div class="max-w-3xl">
          <h1 class="text-5xl font-bold mb-6">
            Профессиональный электромонтаж и сборка щитового оборудования
          </h1>
          <p class="text-xl mb-8 text-primary-100">
            Проектирование, сборка электрощитов, АВР, шкафов управления. Работаем под ключ по всей России.
          </p>
          <div class="flex flex-wrap gap-4">
            <NuxtLink to="/calculator" class="bg-white text-primary-600 px-8 py-3 rounded-lg font-semibold hover:bg-primary-50 transition">
              Рассчитать стоимость
            </NuxtLink>
            <NuxtLink to="/catalog" class="bg-primary-700 text-white px-8 py-3 rounded-lg font-semibold hover:bg-primary-600 transition border-2 border-white">
              Смотреть каталог
            </NuxtLink>
          </div>
        </div>
      </div>
    </section>

    <!-- Quick Actions -->
    <section class="py-12 bg-gray-50">
      <div class="container mx-auto px-4">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <NuxtLink to="/calculator" class="bg-white p-6 rounded-lg shadow hover:shadow-lg transition group">
            <div class="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4 group-hover:bg-primary-200 transition">
              <Icon name="heroicons:calculator" class="w-6 h-6 text-primary-600" />
            </div>
            <h3 class="text-xl font-bold mb-2">Инженерный калькулятор</h3>
            <p class="text-gray-600">Рассчитайте стоимость шкафа онлайн за 2 минуты</p>
          </NuxtLink>

          <NuxtLink to="/services/installation" class="bg-white p-6 rounded-lg shadow hover:shadow-lg transition group">
            <div class="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4 group-hover:bg-green-200 transition">
              <Icon name="heroicons:wrench-screwdriver" class="w-6 h-6 text-green-600" />
            </div>
            <h3 class="text-xl font-bold mb-2">Нужен монтаж?</h3>
            <p class="text-gray-600">Выезд инженера за 2 часа. Фиксированная смета</p>
          </NuxtLink>

          <NuxtLink to="/upload-tz" class="bg-white p-6 rounded-lg shadow hover:shadow-lg transition group">
            <div class="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4 group-hover:bg-purple-200 transition">
              <Icon name="heroicons:document-arrow-up" class="w-6 h-6 text-purple-600" />
            </div>
            <h3 class="text-xl font-bold mb-2">Загрузить ТЗ</h3>
            <p class="text-gray-600">Автоматический расчет по вашей спецификации</p>
          </NuxtLink>
        </div>
      </div>
    </section>

    <!-- Services -->
    <section class="py-16">
      <div class="container mx-auto px-4">
        <h2 class="text-3xl font-bold text-center mb-12">Наши услуги</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <ServiceCard
            v-for="service in services"
            :key="service.id"
            :service="service"
          />
        </div>
      </div>
    </section>

    <!-- Advantages -->
    <section class="py-16 bg-gray-50">
      <div class="container mx-auto px-4">
        <h2 class="text-3xl font-bold text-center mb-12">Почему выбирают нас</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <div class="flex items-start space-x-4">
            <div class="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Icon name="heroicons:shield-check" class="w-6 h-6 text-primary-600" />
            </div>
            <div>
              <h3 class="font-bold text-lg mb-2">Гарантия 5 лет</h3>
              <p class="text-gray-600">Расширенная гарантия на все собранные шкафы</p>
            </div>
          </div>

          <div class="flex items-start space-x-4">
            <div class="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Icon name="heroicons:clock" class="w-6 h-6 text-green-600" />
            </div>
            <div>
              <h3 class="font-bold text-lg mb-2">Выезд за 2 часа</h3>
              <p class="text-gray-600">Оперативный выезд инженера по городу</p>
            </div>
          </div>

          <div class="flex items-start space-x-4">
            <div class="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Icon name="heroicons:document-text" class="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <h3 class="font-bold text-lg mb-2">Фиксированная смета</h3>
              <p class="text-gray-600">Без скрытых доплат и неожиданных расходов</p>
            </div>
          </div>

          <div class="flex items-start space-x-4">
            <div class="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Icon name="heroicons:academic-cap" class="w-6 h-6 text-purple-600" />
            </div>
            <div>
              <h3 class="font-bold text-lg mb-2">Собственная лаборатория</h3>
              <p class="text-gray-600">Электрическая лаборатория с сертификатами</p>
            </div>
          </div>

          <div class="flex items-start space-x-4">
            <div class="w-12 h-12 bg-yellow-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Icon name="heroicons:building-office" class="w-6 h-6 text-yellow-600" />
            </div>
            <div>
              <h3 class="font-bold text-lg mb-2">Собственное производство</h3>
              <p class="text-gray-600">Современный цех сборки щитового оборудования</p>
            </div>
          </div>

          <div class="flex items-start space-x-4">
            <div class="w-12 h-12 bg-red-100 rounded-lg flex items-center justify-center flex-shrink-0">
              <Icon name="heroicons:check-badge" class="w-6 h-6 text-red-600" />
            </div>
            <div>
              <h3 class="font-bold text-lg mb-2">Помощь с энергонадзором</h3>
              <p class="text-gray-600">Полное сопровождение до получения разрешений</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Projects -->
    <section class="py-16">
      <div class="container mx-auto px-4">
        <div class="flex items-center justify-between mb-12">
          <h2 class="text-3xl font-bold">Реализованные проекты</h2>
          <NuxtLink to="/projects" class="text-primary-600 hover:text-primary-700 font-semibold">
            Все проекты →
          </NuxtLink>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <ProjectCard
            v-for="project in projects"
            :key="project.id"
            :project="project"
          />
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="py-16 bg-primary-600 text-white">
      <div class="container mx-auto px-4 text-center">
        <h2 class="text-3xl font-bold mb-4">Остались вопросы?</h2>
        <p class="text-xl mb-8 text-primary-100">
          Получите бесплатную консультацию инженера
        </p>
        <NuxtLink to="/contacts" class="bg-white text-primary-600 px-8 py-3 rounded-lg font-semibold hover:bg-primary-50 transition inline-block">
          Заказать консультацию
        </NuxtLink>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
// SEO
useHead({
  title: 'ЭлектроЩит - Электромонтаж и сборка щитового оборудования',
  meta: [
    { name: 'description', content: 'Профессиональный электромонтаж, проектирование и сборка электрощитового оборудования. Калькулятор стоимости онлайн.' }
  ]
})

// Mock data
const services = [
  { id: 1, title: 'Электромонтаж', description: 'Электромонтажные работы любой сложности', icon: 'wrench-screwdriver', link: '/services/installation' },
  { id: 2, title: 'Проектирование', description: 'Проектирование систем электроснабжения', icon: 'pencil-ruler', link: '/services/design' },
  { id: 3, title: 'Сборка шкафов', description: 'Сборка электрощитов, АВР, шкафов управления', icon: 'cube', link: '/services/assembly' },
  { id: 4, title: 'Пусконаладка', description: 'Пусконаладочные работы и испытания', icon: 'bolt', link: '/services/commissioning' },
]

const projects = [
  { id: 1, title: 'Автоматизация насосной станции', client: 'ЖК "Золотые купола"', power: '250 кВт', image: '/projects/project1.jpg' },
  { id: 2, title: 'Сборка АВР для ТЦ', client: 'ТЦ "Мега"', power: '500 кВт', image: '/projects/project2.jpg' },
  { id: 3, title: 'Электроснабжение завода', client: 'ООО "Промтех"', power: '1200 кВт', image: '/projects/project3.jpg' },
]
</script>
