import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const sms = () => import('./index.vue')

export default [
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'sms', name: 'sms', component: sms }]
  }]
