import template from '@/layouts/admin.vue'
import { role } from '@/router/guards.js'

const roles = () => import('./index.vue')

export default [
  {
    path: '/admin',
    component: template,
    beforeEnter: (to, from, next) => {
      role(to, from, next)
    },
    children: [
      { path: 'roles/:collections?', name: 'roles', component: roles, props: true }]
  }]
