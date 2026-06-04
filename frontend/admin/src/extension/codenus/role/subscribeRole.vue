<template>
  <div class="pa-5 mb-5">
    {{ $t('collection') }}: {{ collection }}
    <r-card v-for="(item,i) in ls" :key="i" class="pa-5 text-pre-line ltr mb-5">
      {{ JSON.stringify(item, null, 4) }}
    </r-card>
  </div>
</template>

<script>
export default {
  name: "subscribeRole",
  props: {
    collection: String,
    roleId: String,
  },
  data() {
    return {
      ls: []
    }
  },
  created() {
    this.$axios.get(`admin/roles/${this.collection}/${this.roleId}`).then(({data}) => {
      this.ls = data
    })
  }
}
</script>
