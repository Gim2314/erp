import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const storage = () => import('./index.vue')

export default [
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'storage', name: 'storage', component: storage }
    ]
  }]
