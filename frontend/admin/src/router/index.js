import codenus_user_routes from '@/extension/codenus/user/route.js'
import codenus_role_routes from '@/extension/codenus/role/route.js'
import codenus_permission_routes from '@/extension/codenus/permission/route.js'
import codenus_sms_routes from '@/extension/codenus/sms/route.js'
import home_page_routes from '@/extension/home/page/route.js'
import codenus_setting_routes from '@/extension/codenus/setting/route.js'
import codenus_storage_routes from '@/extension/codenus/storage/route.js'
import codenus_menu_routes from '@/extension/codenus/menu/route.js'
import codenus_activity_routes from '@/extension/codenus/activity/route.js'
import {createRouter, createWebHistory} from 'vue-router'
import {role} from './guards.js'

import template from '../layouts/admin.vue'

/* {{place new import}} */
const companies = () => import("../views/company.vue");
const accounts = () => import("../views/account.vue");


const base = () => import('../views/dashboard.vue')

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: template,
      beforeEnter: (to, from, next) => {
        role(to, from, next)
      },
      children: [
        {path: '', name: 'base', component: base},
        /* {{place new app route}} */
{ path: "companies", name: "companies", component: companies },
{ path: "accounts", name: "accounts", component: accounts },
      ]
    },
    /* {{place new route}} */
...codenus_user_routes,
...codenus_role_routes,
...codenus_permission_routes,
...codenus_sms_routes,
...home_page_routes,
...codenus_setting_routes,
...codenus_storage_routes,
...codenus_menu_routes,
...codenus_activity_routes,
    {
      path: '/',
      component: template,
      beforeEnter: (to, from, next) => {
        role(to, from, next)
      },
      children: [
        {path: '/:pathMatch(.*)*', name: 'not_found', component: notFound}
      ]
    }
  ],
  scrollBehavior(to, from, savedPosition) {
    return new Promise((resolve) => {
      if (savedPosition) {
        return resolve(savedPosition)
      }
      resolve({behavior: 'smooth', left: 0, top: 0})
    })
  }
})

export default router
