import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const users = () => import('./index.vue')
const login = () => import('./login.vue')
const law = () => import('./law.vue')

export default [
  { path: '/admin/law', name: 'law', component: law },
  { path: '/login/:token?', name: 'login', component: login },
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'users', name: 'users', component: users }]
  }]
