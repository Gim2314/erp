import home from '@/layouts/home.vue'
import template from '@/layouts/user.vue'
import { auth } from '@/router/guards.js'

const profile = () => import('./profile.vue')
const userSetting = () => import('./setting.vue')
const login = () => import('./login.vue')
const law = () => import('./law.vue')

export default [
  {
    path: '/home',
    component: home,
    children: [
      { path: 'law', name: 'law', component: law },
      { path: '/login/:token?', name: 'login', component: login }
    ]
  },
  {
    path: '/user',
    component: template,
    beforeEnter: (to, from, next) => {
      auth(to, from, next)
    },
    children: [
      { path: 'user-settings', name: 'userSettings', component: userSetting },
      { path: 'profile', name: 'profile', component: profile }]
  }]
