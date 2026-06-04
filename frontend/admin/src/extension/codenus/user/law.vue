<template>
  <div v-if="page" class="pages">
    <r-meta
      :description="page.seo_description"
      :keywords="page.seo_keywords"
      :title="page.title"
      :url="$route.fullPath"
    ></r-meta>
    <r-container>
      <h1 class="title-1 font-weight-bold">{{ page.title }}</h1>
      <r-text-editor-preview :text="page.description" class="mt-5"></r-text-editor-preview>
    </r-container>
  </div>
  <div v-else class="text-center my-24 title-1">
    Law Not Found.
  </div>
</template>

<script>
export default {
  name: 'pages',
  data() {
    return {
      page: null
    }
  },
  created() {
    this.get()
  },
  methods: {
    get() {
      this.$axios.get('/home/pages/laws').then(({ data }) => {
        this.page = data
      })
    }
  }
}
</script>
