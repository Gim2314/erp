import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const activities = () => import('./index.vue')
const trash = () => import('./trash.vue')

export default [
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'activities', name: 'activities', component: activities },
      { path: 'trash', name: 'trash', component: trash }
    ]
  }]
