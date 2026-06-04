import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const setting = () => import('./site_setting.vue')

export default [
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'settings', name: 'settings', component: setting }]
  }]
