import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const pages = () => import('./admin.vue')

export default [
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'pages', name: 'pages', component: pages }]
  }]
