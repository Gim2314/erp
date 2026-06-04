import template from '@/layouts/home.vue'

const pages = () => import('./page.vue')

export default [
  {
    path: '/home',
    component: template,
    children: [
      { path: 'pages/:slag', name: 'pages', component: pages, props: true }
    ]
  }]
