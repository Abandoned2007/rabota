// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  devtools: { enabled: true },
  
  modules: [
    '@pinia/nuxt',
    '@nuxtjs/tailwindcss',
    '@nuxt/image',
    '@vueuse/nuxt',
  ],

  runtimeConfig: {
    // Private keys (server-side only)
    apiSecret: '',
    
    // Public keys (exposed to client)
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api/v1',
      wsUrl: process.env.NUXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws',
      siteName: 'ЭлектроЩит',
      siteDescription: 'Промышленный B2B/B2G портал для электромонтажной компании',
    }
  },

  app: {
    head: {
      title: 'ЭлектроЩит - Электромонтаж и сборка щитового оборудования',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Профессиональный электромонтаж, проектирование и сборка электрощитового оборудования. Калькулятор стоимости онлайн.' },
        { name: 'keywords', content: 'электромонтаж, сборка щитов, АВР, шкафы управления, электрощитовое оборудование' }
      ],
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' }
      ]
    }
  },

  css: [
    '~/assets/css/main.css'
  ],

  tailwindcss: {
    configPath: 'tailwind.config.js'
  },

  image: {
    quality: 80,
    formats: ['webp', 'avif'],
  },

  routeRules: {
    // SSR для SEO
    '/': { ssr: true },
    '/catalog/**': { ssr: true },
    '/services/**': { ssr: true },
    '/blog/**': { ssr: true },
    
    // ISR для динамических страниц
    '/products/**': { swr: 3600 }, // 1 час
    
    // SPA для личного кабинета
    '/dashboard/**': { ssr: false },
    '/calculator/**': { ssr: false },
  },

  compatibilityDate: '2024-01-01',
})
