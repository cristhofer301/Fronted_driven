<template>
  <nav class="nav" :class="{ scrolled }">
    <router-link to="/" class="nav-logo">
      <div class="logo-brand">LOBRI<span>CARS</span></div>
      <div class="logo-sub">PRO SYSTEM</div>
    </router-link>

    <ul class="nav-links">
      <li><router-link to="/" class="nav-link" :class="{ active: $route.path === '/' }">Inicio</router-link></li>
      <li><router-link to="/servicios" class="nav-link" :class="{ active: $route.path === '/servicios' }">Servicios</router-link></li>
      <li><router-link to="/agendar" class="nav-link" :class="{ active: $route.path === '/agendar' }">Agendar</router-link></li>
      <li v-if="user?.role === 'admin'">
        <router-link to="/admin" class="nav-link" :class="{ active: $route.path === '/admin' }">Admin</router-link>
      </li>
    </ul>

    <div class="nav-actions">
      <template v-if="!user">
        <router-link to="/login" class="btn btn-primary">Iniciar Sesión</router-link>
      </template>

      <template v-else>

        <!-- Notificaciones -->
        <div class="notif-wrap" ref="notifRef">
          <button class="icon-btn" @click="notifOpen = !notifOpen" :class="{ open: notifOpen }">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
            <span v-if="citasPendientes > 0" class="notif-badge">{{ citasPendientes }}</span>
          </button>

          <transition name="dropdown-anim">
            <div v-if="notifOpen" class="notif-dropdown">
              <div class="notif-header">
                <span>Notificaciones</span>
                <span class="notif-count">{{ citasPendientes }} pendientes</span>
              </div>
              <div v-if="citasProximas.length === 0" class="notif-empty">
                <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
                <p>Sin citas próximas</p>
              </div>
              <div v-else class="notif-list">
                <div v-for="cita in citasProximas" :key="cita.id" class="notif-item">
                  <div class="notif-dot" :class="estadoColor(cita.estado)"></div>
                  <div class="notif-info">
                    <span class="notif-servicio">{{ cita.servicio }}</span>
                    <span class="notif-fecha">{{ formatFecha(cita.fecha) }} · {{ cita.hora }}</span>
                  </div>
                  <span class="notif-estado" :class="estadoColor(cita.estado)">{{ cita.estado }}</span>
                </div>
              </div>
              <button class="notif-ver-todas" @click="goTo('/perfil'); notifOpen = false">
                Ver todas mis citas →
              </button>
            </div>
          </transition>
        </div>

        <!-- Avatar + Dropdown usuario -->
        <div class="user-menu" ref="menuRef">
          <button class="user-avatar" @click="menuOpen = !menuOpen" :class="{ open: menuOpen }">
            <span class="avatar-letter">{{ nombreInicial }}</span>
            <span class="avatar-ring"></span>
          </button>

          <transition name="dropdown-anim">
            <div v-if="menuOpen" class="user-dropdown">

              <!-- Header -->
              <div class="dropdown-header">
                <div class="dh-avatar">{{ nombreInicial }}</div>
                <div class="dh-info">
                  <span class="dh-name">{{ user.nombre }}</span>
                  <span class="dh-email">{{ user.email }}</span>
                  <span class="dh-role">
                    <span class="dh-dot"></span>
                    {{ user.role === 'admin' ? 'Administrador' : 'Cliente' }}
                  </span>
                </div>
              </div>

              <!-- Stats rápidas (solo cliente) -->
              <div v-if="user.role !== 'admin'" class="dropdown-stats">
                <div class="dstat">
                  <span class="dstat-val">{{ totalCitas }}</span>
                  <span class="dstat-label">Citas</span>
                </div>
                <div class="dstat-div"></div>
                <div class="dstat">
                  <span class="dstat-val">{{ citasPendientes }}</span>
                  <span class="dstat-label">Pendientes</span>
                </div>
                <div class="dstat-div"></div>
                <div class="dstat">
                  <span class="dstat-val">{{ citasCompletadas }}</span>
                  <span class="dstat-label">Completadas</span>
                </div>
              </div>

              <div class="dropdown-divider"></div>

              <!-- Items -->
              <div class="dropdown-body">
                <button class="dropdown-item" @click="goTo('/perfil')">
                  <span class="item-icon">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                  </span>
                  <span class="item-text">Mi Perfil</span>
                  <svg class="item-arrow" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
                </button>

                <button v-if="user.role !== 'admin'" class="dropdown-item" @click="goTo('/agendar')">
                  <span class="item-icon">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                  </span>
                  <span class="item-text">Agendar Cita</span>
                  <svg class="item-arrow" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
                </button>

                <button v-if="user.role !== 'admin'" class="dropdown-item" @click="goTo('/perfil')">
                  <span class="item-icon">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
                  </span>
                  <span class="item-text">Mis Citas</span>
                  <span v-if="citasPendientes > 0" class="item-badge">{{ citasPendientes }}</span>
                  <svg class="item-arrow" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
                </button>

                <button v-if="user.role !== 'admin'" class="dropdown-item" @click="goTo('/servicios')">
                  <span class="item-icon">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M4.93 4.93a10 10 0 0 0 0 14.14"/></svg>
                  </span>
                  <span class="item-text">Nuestros Servicios</span>
                  <svg class="item-arrow" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
                </button>

                <button v-if="user.role === 'admin'" class="dropdown-item item-admin" @click="goTo('/admin')">
                  <span class="item-icon">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                  </span>
                  <span class="item-text">Panel Admin</span>
                  <svg class="item-arrow" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
                </button>
              </div>

              <div class="dropdown-divider"></div>

              <!-- Logout -->
              <button class="dropdown-item item-logout" @click="handleLogout">
                <span class="item-icon">
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
                </span>
                <span class="item-text">Cerrar Sesión</span>
              </button>

            </div>
          </transition>
        </div>
      </template>

      <button class="nav-toggle" @click="mobileOpen = !mobileOpen" :class="{ open: mobileOpen }">
        <span></span><span></span><span></span>
      </button>
    </div>
  </nav>

  <!-- Mobile menu -->
  <transition name="mobile-anim">
    <div v-if="mobileOpen" class="nav-mobile-menu">
      <router-link to="/" class="mob-link" @click="mobileOpen = false">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>
        Inicio
      </router-link>
      <router-link to="/servicios" class="mob-link" @click="mobileOpen = false">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M4.93 4.93a10 10 0 0 0 0 14.14"/></svg>
        Servicios
      </router-link>
      <router-link to="/agendar" class="mob-link" @click="mobileOpen = false">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
        Agendar
      </router-link>
      <router-link v-if="user?.role === 'admin'" to="/admin" class="mob-link" @click="mobileOpen = false">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        Admin
      </router-link>
      <div class="mob-actions">
        <router-link v-if="!user" to="/login" class="btn btn-primary" @click="mobileOpen = false">Iniciar Sesión</router-link>
        <template v-else>
          <router-link to="/perfil" class="mob-link" @click="mobileOpen = false">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            Mi Perfil
          </router-link>
          <button class="mob-logout" @click="handleLogout">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
            Cerrar Sesión
          </button>
        </template>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useCitasStore } from '../stores/citas'
import { storeToRefs } from 'pinia'

const auth = useAuthStore()
const citasStore = useCitasStore()
const { user } = storeToRefs(auth)
const { citas } = storeToRefs(citasStore)
const router = useRouter()

const scrolled   = ref(false)
const menuOpen   = ref(false)
const notifOpen  = ref(false)
const mobileOpen = ref(false)
const menuRef    = ref(null)
const notifRef   = ref(null)

// Inicial del nombre (usa nombre, no name)
const nombreInicial = computed(() => {
  const n = user.value?.nombre || user.value?.name || '?'
  return n.charAt(0).toUpperCase()
})

// Citas computadas
const totalCitas       = computed(() => citas.value.length)
const citasPendientes  = computed(() => citas.value.filter(c => c.estado === 'pendiente').length)
const citasCompletadas = computed(() => citas.value.filter(c => c.estado === 'completada').length)
const citasProximas    = computed(() => citas.value.filter(c => c.estado === 'pendiente').slice(0, 4))

function estadoColor(estado) {
  return {
    pendiente:  'estado-pendiente',
    completada: 'estado-completada',
    cancelada:  'estado-cancelada',
  }[estado] || ''
}

function formatFecha(fecha) {
  if (!fecha) return ''
  const [y, m, d] = fecha.split('-')
  const meses = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
  return `${d} ${meses[parseInt(m) - 1]}`
}

function goTo(path) {
  menuOpen.value = false
  notifOpen.value = false
  router.push(path)
}

function handleLogout() {
  menuOpen.value = false
  mobileOpen.value = false
  auth.logout()
  window.location.href = '/'
}

function onScroll() { scrolled.value = window.scrollY > 20 }

function onClickOutside(e) {
  if (menuRef.value  && !menuRef.value.contains(e.target))  menuOpen.value  = false
  if (notifRef.value && !notifRef.value.contains(e.target)) notifOpen.value = false
}

onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
  document.addEventListener('click', onClickOutside)
  if (auth.isLoggedIn) citasStore.fetchCitas()
})
onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
  document.removeEventListener('click', onClickOutside)
})
</script>

<style scoped>
/* ── NAV ── */
.nav {
  position: fixed; top: 0; left: 0; right: 0;
  z-index: 1000; height: var(--nav-height, 64px);
  padding: 0 4rem;
  background: rgba(5,5,5,0.92);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(220,38,38,0.1);
  display: flex; align-items: center; justify-content: space-between;
  transition: all 0.3s ease;
}
.nav.scrolled {
  background: rgba(3,3,3,0.97);
  border-bottom-color: rgba(220,38,38,0.2);
  box-shadow: 0 4px 30px rgba(0,0,0,0.4), 0 1px 0 rgba(220,38,38,0.1);
}

/* Logo */
.nav-logo { display: flex; flex-direction: column; text-decoration: none; line-height: 1; }
.logo-brand {
  font-family: 'Montserrat', sans-serif;
  font-size: 1.25rem; font-weight: 900;
  color: white; letter-spacing: 1px; line-height: 1;
}
.logo-brand span { color: #dc2626; }
.logo-sub {
  font-size: 0.55rem; letter-spacing: 3.5px;
  color: rgba(220,38,38,0.6); text-transform: uppercase;
  margin-top: 1px;
}

/* Links */
.nav-links { display: flex; gap: 0.2rem; list-style: none; margin: 0; padding: 0; }
.nav-link {
  padding: 0.45rem 0.95rem;
  color: rgba(255,255,255,0.5);
  font-weight: 600; font-size: 0.84rem;
  border-radius: 7px; transition: all 0.25s ease;
}
.nav-link:hover { color: white; background: rgba(255,255,255,0.06); }
.nav-link.active { color: white; background: #dc2626; box-shadow: 0 3px 14px rgba(220,38,38,0.3); }

/* Actions */
.nav-actions { display: flex; align-items: center; gap: 0.6rem; }

/* Icon button (notificaciones) */
.icon-btn {
  position: relative;
  width: 38px; height: 38px; border-radius: 10px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  color: rgba(255,255,255,0.45);
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; transition: all 0.22s;
}
.icon-btn:hover, .icon-btn.open {
  background: rgba(220,38,38,0.08);
  border-color: rgba(220,38,38,0.25);
  color: white;
}
.notif-badge {
  position: absolute; top: -4px; right: -4px;
  min-width: 16px; height: 16px; border-radius: 8px;
  background: #dc2626;
  font-size: 0.58rem; font-weight: 800; color: white;
  display: flex; align-items: center; justify-content: center;
  padding: 0 3px;
  border: 2px solid #050505;
}

/* Notif dropdown */
.notif-wrap { position: relative; }
.notif-dropdown {
  position: absolute; top: calc(100% + 12px); right: 0;
  width: 300px;
  background: #0f0f0f;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 14px; overflow: hidden;
  z-index: 10000;
  box-shadow: 0 20px 60px rgba(0,0,0,0.6), 0 0 0 1px rgba(220,38,38,0.08);
}
.notif-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.9rem 1rem 0.75rem;
  font-size: 0.8rem; font-weight: 700; color: white;
  border-bottom: 1px solid rgba(255,255,255,0.06);
}
.notif-count {
  font-size: 0.65rem; font-weight: 600;
  color: rgba(220,38,38,0.8);
  background: rgba(220,38,38,0.08);
  padding: 0.15rem 0.5rem; border-radius: 20px;
}
.notif-empty {
  display: flex; flex-direction: column; align-items: center; gap: 0.5rem;
  padding: 2rem; color: rgba(255,255,255,0.2); font-size: 0.78rem;
}
.notif-list { padding: 0.4rem; }
.notif-item {
  display: flex; align-items: center; gap: 0.7rem;
  padding: 0.6rem 0.65rem; border-radius: 8px;
  transition: background 0.2s; cursor: default;
}
.notif-item:hover { background: rgba(255,255,255,0.04); }
.notif-dot {
  width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0;
}
.estado-pendiente  { background: #f59e0b; }
.estado-completada { background: #22c55e; }
.estado-cancelada  { background: #ef4444; }
.notif-info { flex: 1; min-width: 0; }
.notif-servicio {
  display: block; font-size: 0.8rem; font-weight: 600; color: rgba(255,255,255,0.8);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.notif-fecha {
  display: block; font-size: 0.68rem; color: rgba(255,255,255,0.3); margin-top: 1px;
}
.notif-estado {
  font-size: 0.62rem; font-weight: 700; text-transform: capitalize; padding: 0.15rem 0.45rem;
  border-radius: 20px; flex-shrink: 0;
}
.estado-pendiente.notif-estado  { color: #f59e0b; background: rgba(245,158,11,0.1); }
.estado-completada.notif-estado { color: #22c55e; background: rgba(34,197,94,0.1); }
.estado-cancelada.notif-estado  { color: #ef4444; background: rgba(239,68,68,0.1); }
.notif-ver-todas {
  width: 100%; padding: 0.75rem;
  background: rgba(220,38,38,0.06);
  border: none; border-top: 1px solid rgba(255,255,255,0.06);
  color: rgba(220,38,38,0.8);
  font-family: inherit; font-size: 0.78rem; font-weight: 700;
  cursor: pointer; transition: all 0.2s; text-align: center;
}
.notif-ver-todas:hover { background: rgba(220,38,38,0.12); color: #dc2626; }

/* Avatar */
.user-menu { position: relative; }
.user-avatar {
  position: relative;
  width: 40px; height: 40px; border-radius: 50%;
  background: linear-gradient(135deg, #dc2626, #7f1d1d);
  border: none; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 0 0 rgba(220,38,38,0.4);
  transition: all 0.3s ease;
  overflow: visible;
}
.user-avatar:hover { transform: scale(1.08); box-shadow: 0 0 0 3px rgba(220,38,38,0.25); }
.user-avatar.open  { box-shadow: 0 0 0 3px rgba(220,38,38,0.4); }
.avatar-letter {
  font-family: 'Montserrat', sans-serif;
  font-size: 1rem; font-weight: 900; color: white;
  position: relative; z-index: 1;
}
.avatar-ring {
  position: absolute; inset: -3px; border-radius: 50%;
  background: conic-gradient(from 0deg, #dc2626 0%, transparent 60%, #dc2626 100%);
  animation: spin 3s linear infinite;
  opacity: 0; transition: opacity 0.3s;
}
.user-avatar.open .avatar-ring,
.user-avatar:hover .avatar-ring { opacity: 0.6; }
@keyframes spin { to { transform: rotate(360deg) } }

/* Dropdown */
.user-dropdown {
  position: absolute; top: calc(100% + 12px); right: 0;
  width: 260px;
  background: #0f0f0f;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 14px; overflow: hidden;
  z-index: 10000;
  box-shadow: 0 20px 60px rgba(0,0,0,0.6), 0 0 0 1px rgba(220,38,38,0.1);
}
.user-dropdown::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, transparent, #dc2626, transparent);
}

/* Header dropdown */
.dropdown-header {
  display: flex; align-items: center; gap: 0.85rem;
  padding: 1.1rem 1.1rem 0.85rem;
}
.dh-avatar {
  width: 40px; height: 40px; border-radius: 50%; flex-shrink: 0;
  background: linear-gradient(135deg, #dc2626, #7f1d1d);
  display: flex; align-items: center; justify-content: center;
  font-family: 'Montserrat', sans-serif;
  font-size: 1rem; font-weight: 900; color: white;
}
.dh-info { display: flex; flex-direction: column; gap: 0.1rem; overflow: hidden; }
.dh-name {
  font-size: 0.88rem; font-weight: 700; color: white;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.dh-email {
  font-size: 0.65rem; color: rgba(255,255,255,0.25);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.dh-role {
  display: flex; align-items: center; gap: 0.35rem;
  font-size: 0.65rem; color: rgba(255,255,255,0.35);
  margin-top: 0.1rem;
}
.dh-dot {
  width: 5px; height: 5px; border-radius: 50%;
  background: #22c55e;
  animation: blink 2s infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }

/* Stats rápidas */
.dropdown-stats {
  display: flex; align-items: center; justify-content: space-around;
  padding: 0.65rem 1rem;
  background: rgba(255,255,255,0.02);
  border-top: 1px solid rgba(255,255,255,0.05);
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.dstat { display: flex; flex-direction: column; align-items: center; gap: 0.1rem; }
.dstat-val {
  font-family: 'Montserrat', sans-serif;
  font-size: 1.1rem; font-weight: 900; color: #dc2626;
}
.dstat-label { font-size: 0.58rem; color: rgba(255,255,255,0.25); text-transform: uppercase; letter-spacing: 0.5px; }
.dstat-div { width: 1px; height: 28px; background: rgba(255,255,255,0.07); }

.dropdown-divider { height: 1px; background: rgba(255,255,255,0.06); margin: 0 0.7rem; }

/* Items */
.dropdown-body { padding: 0.4rem 0.5rem; }
.dropdown-item {
  width: 100%; padding: 0.65rem 0.7rem;
  display: flex; align-items: center; gap: 0.7rem;
  background: transparent; border: none; border-radius: 8px;
  color: rgba(255,255,255,0.5);
  font-family: inherit; font-size: 0.83rem; font-weight: 600;
  cursor: pointer; text-align: left;
  transition: all 0.2s ease;
}
.dropdown-item:hover { color: white; background: rgba(255,255,255,0.06); }
.item-icon {
  width: 28px; height: 28px; border-radius: 7px;
  background: rgba(255,255,255,0.05);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; transition: background 0.2s;
}
.dropdown-item:hover .item-icon { background: rgba(220,38,38,0.12); color: #dc2626; }
.item-text { flex: 1; }
.item-badge {
  min-width: 18px; height: 18px; border-radius: 9px;
  background: #dc2626;
  font-size: 0.6rem; font-weight: 800; color: white;
  display: flex; align-items: center; justify-content: center;
  padding: 0 4px;
}
.item-arrow {
  color: rgba(255,255,255,0.15);
  transition: transform 0.2s, color 0.2s;
}
.dropdown-item:hover .item-arrow { transform: translateX(2px); color: rgba(255,255,255,0.4); }

.item-admin:hover .item-icon { background: rgba(220,38,38,0.15); color: #dc2626; }

.item-logout {
  margin: 0.4rem 0.5rem 0.5rem;
  width: calc(100% - 1rem);
  border-radius: 8px;
  color: rgba(239,68,68,0.7);
}
.item-logout:hover { color: #ef4444; background: rgba(239,68,68,0.08); }
.item-logout:hover .item-icon { background: rgba(239,68,68,0.12); color: #ef4444; }

/* Animations */
.dropdown-anim-enter-active { animation: dropIn 0.22s cubic-bezier(0.16, 1, 0.3, 1); }
.dropdown-anim-leave-active { animation: dropOut 0.16s ease; }
@keyframes dropIn  { from { opacity:0; transform: translateY(-8px) scale(0.97); } to { opacity:1; transform: translateY(0) scale(1); } }
@keyframes dropOut { from { opacity:1; transform: translateY(0) scale(1); } to { opacity:0; transform: translateY(-6px) scale(0.97); } }

/* Toggle */
.nav-toggle {
  display: none; flex-direction: column; gap: 5px;
  background: transparent; border: none; padding: 8px; cursor: pointer;
}
.nav-toggle span {
  display: block; width: 22px; height: 2px;
  background: rgba(255,255,255,0.7); border-radius: 2px;
  transition: all 0.3s ease;
}
.nav-toggle.open span:nth-child(1) { transform: translateY(7px) rotate(45deg); background: white; }
.nav-toggle.open span:nth-child(2) { opacity: 0; }
.nav-toggle.open span:nth-child(3) { transform: translateY(-7px) rotate(-45deg); background: white; }

/* Mobile */
.nav-mobile-menu {
  position: fixed; top: var(--nav-height, 64px); left: 0; right: 0;
  background: rgba(6,6,6,0.98);
  border-bottom: 1px solid rgba(220,38,38,0.15);
  padding: 1rem; z-index: 999;
  display: flex; flex-direction: column; gap: 0.2rem;
  backdrop-filter: blur(16px);
}
.mob-link {
  display: flex; align-items: center; gap: 0.65rem;
  padding: 0.72rem 0.9rem;
  color: rgba(255,255,255,0.5); font-weight: 600; font-size: 0.88rem;
  border-radius: 9px; text-decoration: none;
  transition: all 0.22s;
}
.mob-link:hover { color: white; background: rgba(255,255,255,0.05); }
.mob-actions {
  margin-top: 0.5rem; padding-top: 0.8rem;
  border-top: 1px solid rgba(255,255,255,0.07);
  display: flex; flex-direction: column; gap: 0.4rem;
}
.mob-logout {
  width: 100%; padding: 0.75rem;
  display: flex; align-items: center; justify-content: center; gap: 0.5rem;
  background: rgba(239,68,68,0.08);
  border: 1px solid rgba(239,68,68,0.2);
  border-radius: 9px; color: rgba(239,68,68,0.8);
  font-family: inherit; font-size: 0.88rem; font-weight: 700;
  cursor: pointer; transition: all 0.22s;
}
.mob-logout:hover { background: rgba(239,68,68,0.15); color: #ef4444; }

.mobile-anim-enter-active { animation: mobileIn 0.25s ease; }
.mobile-anim-leave-active { animation: mobileOut 0.2s ease; }
@keyframes mobileIn  { from { opacity:0; transform:translateY(-10px) } to { opacity:1; transform:translateY(0) } }
@keyframes mobileOut { from { opacity:1; transform:translateY(0) } to { opacity:0; transform:translateY(-10px) } }

/* Btn primario */
.btn-primary {
  padding: 0.5rem 1.2rem;
  background: #dc2626; border-radius: 8px;
  color: white; font-size: 0.85rem; font-weight: 700;
  text-decoration: none; transition: all 0.22s;
  box-shadow: 0 3px 14px rgba(220,38,38,0.25);
}
.btn-primary:hover { background: #b91c1c; transform: translateY(-1px); }

@media (max-width: 768px) {
  .nav { padding: 0 1.2rem; }
  .nav-links { display: none; }
  .nav-actions .btn-primary { display: none; }
  .icon-btn { display: none; }
  .nav-toggle { display: flex; }
}
</style>