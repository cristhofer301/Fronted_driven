<<<<<<< refs/remotes/origin/ajustes/cris
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'
import { useCitasStore } from './stores/citas'
import './assets/global.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

const auth = useAuthStore()
const citas = useCitasStore()

// Esperar a que auth.init() termine ANTES de montar la app
auth.init().then(() => {
  citas.init()
  app.mount('#app')
})
=======
# app/__init__.py
>>>>>>> local
