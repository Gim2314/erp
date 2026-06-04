<template>
  <div class="pages" v-if="page">
    <r-meta
      :title="page.title"
      :description="page.seo_description"
      :keywords="page.seo_keywords"
      :url="$route.fullPath"
    ></r-meta>
    <r-container>
      <h1 class="font-weight-bold">{{ page.title }}</h1>
      <r-text-editor-preview class="mt-5" :text="page.description"></r-text-editor-preview>
    </r-container>
  </div>
  <div v-else-if="loading" class="text-center my-24 title-1">
    <r-progress-circle class="mb-5 color-two-text" indeterminate size="100" width="5"></r-progress-circle>
    <br>
    {{ $t('loading') }}
  </div>
  <div v-else class="text-center my-24 title-1">
    {{ $t('page_not_found') }}
  </div>
</template>

<script>
export default {
  name: "pages",
  props: {
    slag: String,
  },
  data() {
    return {
      page: null,
      loading: false
    };
  },
  created() {
    this.get();
  },
  watch: {
    slag: function() {
      this.get();
    },
  },
  methods: {
    get() {
      this.loading = true
      this.page = null
      this.$axios.get("/home/pages/" + this.slag).then(({ data }) => {
        this.page = data;
      }).finally(() => {
        this.loading = false
      });
    },
  },
};
</script>
