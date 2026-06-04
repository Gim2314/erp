<template>
  <r-card v-if="user" class="w-full h-full">
    <div class="text-center">{{ $t('new_users') }}</div>
    <r-chart :dark="dark" :options="user"></r-chart>
  </r-card>
</template>
<script>
export default {
  name: 'userChart',
  props: {
    dark: Boolean
  },
  data() {
    return {
      user: null
    }
  },
  created() {
    this.get_chart()
  },
  methods: {
    modify(chart) {
      const that = this
      chart['tooltip'] = {
        y: {
          formatter: function(val) {
            return that.$n(val)
          }
        }
      }
      let r = []
      if (chart.labelType === 'date') {
        chart['xaxis']['categories'].forEach((item) => {
          r.push(that.$d(new Date(item), 'medium'))
        })
        chart['xaxis']['categories'] = r
      }
      chart['series'].forEach((item) => {
        item.name = that.$t(item.name)
      })
      if (!chart['yaxis']) {
        chart['yaxis'] = {}
      }
      if (!chart['yaxis']['labels']) {
        chart['yaxis']['labels'] = {}
      }

      chart['yaxis']['labels']['formatter'] = function(val) {
        return that.$n(val)
      }
      return chart
    },
    get_chart() {
      this.$axios.get('admin/user/chart').then(({ data }) => {
        this.user = this.modify(data.user)
      })
    }
  }
}
</script>

<style lang="scss">

</style>
