<template>
  <div class="min-h-screen bg-gray-50 py-8">
    <div class="container mx-auto px-4">
      <h1 class="text-3xl font-bold mb-8 text-center">Инженерный калькулятор</h1>
      
      <!-- Progress Steps -->
      <div class="mb-8">
        <div class="flex items-center justify-center">
          <div v-for="(step, index) in steps" :key="index" class="flex items-center">
            <div 
              class="w-10 h-10 rounded-full flex items-center justify-center font-bold transition"
              :class="currentStep >= index + 1 ? 'bg-primary-600 text-white' : 'bg-gray-300 text-gray-600'"
            >
              {{ index + 1 }}
            </div>
            <div 
              v-if="index < steps.length - 1" 
              class="w-16 h-1 mx-2"
              :class="currentStep > index + 1 ? 'bg-primary-600' : 'bg-gray-300'"
            />
          </div>
        </div>
        <div class="flex justify-center mt-2 text-sm text-gray-600">
          <span v-for="(step, index) in steps" :key="index" class="mx-4">
            {{ step }}
          </span>
        </div>
      </div>

      <!-- Step Content -->
      <div class="max-w-4xl mx-auto bg-white rounded-lg shadow-lg p-8">
        <!-- Step 1: Cabinet Type -->
        <div v-if="currentStep === 1">
          <h2 class="text-2xl font-bold mb-6">Выберите тип изделия</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <button
              v-for="type in cabinetTypes"
              :key="type.value"
              @click="selectCabinetType(type.value)"
              class="p-6 border-2 rounded-lg text-left transition hover:border-primary-500 hover:shadow-md"
              :class="form.cabinetType === type.value ? 'border-primary-500 bg-primary-50' : 'border-gray-200'"
            >
              <div class="text-3xl mb-2">{{ type.icon }}</div>
              <h3 class="font-bold mb-1">{{ type.label }}</h3>
              <p class="text-sm text-gray-600">{{ type.description }}</p>
            </button>
          </div>
        </div>

        <!-- Step 2: Technical Parameters -->
        <div v-if="currentStep === 2">
          <h2 class="text-2xl font-bold mb-6">Технические параметры</h2>
          <div class="space-y-6">
            <!-- Rated Current -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                Номинальный ток: {{ form.ratedCurrent }}А
              </label>
              <input 
                type="range" 
                v-model="form.ratedCurrent" 
                min="25" 
                max="6300" 
                step="1"
                class="w-full"
              />
              <div class="flex justify-between text-sm text-gray-500 mt-1">
                <span>25А</span>
                <span>6300А</span>
              </div>
            </div>

            <!-- Number of Inputs -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Количество вводов</label>
              <div class="flex space-x-4">
                <label class="flex items-center">
                  <input type="radio" v-model="form.numberOfInputs" :value="1" class="mr-2" />
                  1 (основной)
                </label>
                <label class="flex items-center">
                  <input type="radio" v-model="form.numberOfInputs" :value="2" class="mr-2" />
                  2 (осн+резерв)
                </label>
              </div>
            </div>

            <!-- IP Rating -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Степень защиты IP</label>
              <div class="grid grid-cols-2 md:grid-cols-5 gap-2">
                <button
                  v-for="ip in ipRatings"
                  :key="ip"
                  @click="form.ipRating = ip"
                  class="p-3 border-2 rounded-lg text-center transition hover:border-primary-500"
                  :class="form.ipRating === ip ? 'border-primary-500 bg-primary-50' : 'border-gray-200'"
                >
                  {{ ip }}
                </button>
              </div>
            </div>

            <!-- Material -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Материал корпуса</label>
              <div class="grid grid-cols-1 md:grid-cols-3 gap-2">
                <button
                  v-for="material in materials"
                  :key="material.value"
                  @click="form.material = material.value"
                  class="p-3 border-2 rounded-lg text-center transition hover:border-primary-500"
                  :class="form.material === material.value ? 'border-primary-500 bg-primary-50' : 'border-gray-200'"
                >
                  {{ material.label }}
                </button>
              </div>
            </div>

            <!-- Outgoing Lines -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                Количество отходящих линий
              </label>
              <input 
                type="number" 
                v-model="form.numberOfOutgoingLines" 
                min="1" 
                max="100"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
          </div>
        </div>

        <!-- Step 3: Brand Selection -->
        <div v-if="currentStep === 3">
          <h2 class="text-2xl font-bold mb-6">Выберите бренд комплектующих</h2>
          <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
            <button
              v-for="brand in brands"
              :key="brand.id"
              @click="form.brandId = brand.id"
              class="p-6 border-2 rounded-lg text-center transition hover:border-primary-500 hover:shadow-md"
              :class="form.brandId === brand.id ? 'border-primary-500 bg-primary-50' : 'border-gray-200'"
            >
              <div class="font-bold text-lg">{{ brand.name }}</div>
              <div class="text-sm text-gray-600 mt-1">{{ brand.country }}</div>
            </button>
          </div>
        </div>

        <!-- Step 4: Result -->
        <div v-if="currentStep === 4">
          <h2 class="text-2xl font-bold mb-6">Результат расчёта</h2>
          
          <div class="bg-gradient-to-br from-primary-50 to-primary-100 rounded-lg p-6 mb-6">
            <div class="text-center">
              <div class="text-sm text-gray-600 mb-2">Итоговая стоимость</div>
              <div class="text-5xl font-bold text-primary-600">
                {{ formattedTotalPrice }} ₽
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div class="bg-gray-50 rounded-lg p-4 text-center">
              <div class="text-sm text-gray-600">Вес</div>
              <div class="text-xl font-bold">{{ result.estimatedWeight }} кг</div>
            </div>
            <div class="bg-gray-50 rounded-lg p-4 text-center">
              <div class="text-sm text-gray-600">Габариты</div>
              <div class="text-xl font-bold">{{ result.dimensions }}</div>
            </div>
            <div class="bg-gray-50 rounded-lg p-4 text-center">
              <div class="text-sm text-gray-600">Срок изготовления</div>
              <div class="text-xl font-bold">{{ result.manufacturingDays }} дн.</div>
            </div>
          </div>

          <!-- Actions -->
          <div class="flex flex-wrap gap-4">
            <button @click="downloadPDF" class="flex-1 bg-red-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-red-700 transition">
              📄 Скачать PDF
            </button>
            <button @click="downloadExcel" class="flex-1 bg-green-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-700 transition">
              📊 Скачать Excel
            </button>
            <button @click="submitForCalculation" class="flex-1 bg-primary-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-primary-700 transition">
              📧 Отправить на точный расчёт
            </button>
          </div>
        </div>

        <!-- Navigation Buttons -->
        <div class="flex justify-between mt-8 pt-6 border-t">
          <button 
            v-if="currentStep > 1" 
            @click="previousStep"
            class="px-6 py-3 border-2 border-gray-300 rounded-lg font-semibold hover:bg-gray-50 transition"
          >
            ← Назад
          </button>
          <div v-else />
          
          <button 
            v-if="currentStep < 4" 
            @click="nextStep"
            :disabled="!canProceed"
            class="px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Далее →
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const currentStep = ref(1)
const steps = ['Тип изделия', 'Параметры', 'Бренд', 'Результат']

const form = reactive({
  cabinetType: '',
  ratedCurrent: 100,
  numberOfInputs: 1,
  hasAvr: false,
  executionType: 'wall_mounted',
  ipRating: 'IP54',
  climateExecution: 'УХЛ4',
  material: 'metal',
  mountingType: 'wall',
  numberOfOutgoingLines: 4,
  hasGsm: false,
  hasEthernet: false,
  hasWifi: false,
  brandId: null as number | null
})

const result = reactive({
  basePrice: 0,
  componentsPrice: 0,
  assemblyPrice: 0,
  deliveryPrice: 0,
  totalPrice: 0,
  estimatedWeight: 0,
  dimensions: '',
  manufacturingDays: 0
})

const cabinetTypes = [
  { value: 'control_cabinet', label: 'Шкаф управления (ЩУ)', icon: '🎛️', description: 'Управление оборудованием' },
  { value: 'avr', label: 'АВР', icon: '⚡', description: 'Автоматический ввод резерва' },
  { value: 'distribution', label: 'Распределительный щит', icon: '📊', description: 'ЩР/ЩО' },
  { value: 'pump_control', label: 'Шкаф управления насосами', icon: '💧', description: 'ШАУ/ШУВ' },
  { value: 'power_box', label: 'Ящик силовой', icon: '🔌', description: 'ЯРП/ЯРВ' },
  { value: 'input_distribution', label: 'ВРУ', icon: '🏭', description: 'Вводно-распределительное устройство' },
]

const ipRatings = ['IP20', 'IP31', 'IP54', 'IP65', 'IP67']

const materials = [
  { value: 'metal', label: 'Металл' },
  { value: 'stainless', label: 'Нержавейка' },
  { value: 'plastic', label: 'Пластик' },
]

const brands = [
  { id: 1, name: 'ABB', country: 'Швеция/Швейцария' },
  { id: 2, name: 'Schneider', country: 'Франция' },
  { id: 3, name: 'IEK', country: 'Россия' },
  { id: 4, name: 'EKF', country: 'Россия' },
  { id: 5, name: 'Legrand', country: 'Франция' },
  { id: 6, name: 'Siemens', country: 'Германия' },
  { id: 7, name: 'КЭАЗ', country: 'Россия' },
]

const canProceed = computed(() => {
  if (currentStep.value === 1) return !!form.cabinetType
  if (currentStep.value === 2) return !!form.ipRating && !!form.material && form.numberOfOutgoingLines > 0
  if (currentStep.value === 3) return !!form.brandId
  return true
})

const formattedTotalPrice = computed(() => {
  return result.totalPrice.toLocaleString('ru-RU')
})

function selectCabinetType(type: string) {
  form.cabinetType = type
}

function nextStep() {
  if (currentStep.value === 3) {
    calculateResult()
  }
  if (currentStep.value < 4) {
    currentStep.value++
  }
}

function previousStep() {
  if (currentStep.value > 1) {
    currentStep.value--
  }
}

function calculateResult() {
  // Mock calculation
  const basePrice = form.ratedCurrent * 50 + (form.ipRating === 'IP65' ? 5000 : 2000)
  const componentsPrice = form.numberOfOutgoingLines * 1500
  const assemblyPrice = (basePrice + componentsPrice) * 0.3
  const deliveryPrice = 2000
  
  result.basePrice = basePrice
  result.componentsPrice = componentsPrice
  result.assemblyPrice = assemblyPrice
  result.deliveryPrice = deliveryPrice
  result.totalPrice = basePrice + componentsPrice + assemblyPrice + deliveryPrice
  result.estimatedWeight = Math.round(form.ratedCurrent / 10)
  result.dimensions = `${800 + form.numberOfOutgoingLines * 50}x${400}x${200}`
  result.manufacturingDays = 7 + Math.floor(form.numberOfOutgoingLines / 5)
}

function downloadPDF() {
  alert('Генерация PDF спецификации...')
}

function downloadExcel() {
  alert('Генерация Excel спецификации...')
}

function submitForCalculation() {
  alert('Заявка отправлена на точный расчёт!')
}

useHead({
  title: 'Инженерный калькулятор - ЭлектроЩит',
  meta: [
    { name: 'description', content: 'Рассчитайте стоимость электрощита онлайн. Пошаговый калькулятор с мгновенным расчётом.' }
  ]
})
</script>
