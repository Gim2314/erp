<template>
  <r-container class="container-fluid">
    <r-table-crud :actions="[{name:'eye',icon:$r.icons.eye,color:'info'}]"
                  link="admin/activities"
                  @eye="open"
    ></r-table-crud>
    <r-modal v-model="show" full-width position="bottom">
      <r-container v-if="item.type==='update'">
        <template v-for="(nw,i) in item.new">
          <r-row v-if="!is_same(item.old[i],item.new[i])" :key="i" class="color-row mb-3">
            <r-col class="col-12">{{ $t(i) }}</r-col>
            <r-col class="col-5">{{ item.old[i] }}</r-col>
            <r-col class="col-2">=></r-col>
            <r-col class="col-5">{{ nw }}</r-col>
          </r-row>
        </template>
      </r-container>
      <div v-else class="text-center title-1 mt-10">{{ item.type }}</div>
    </r-modal>
  </r-container>
</template>

<script>
export default {
  name: "renus-activity",
  data() {
    return {
      show: false,
      item: null
    }
  },
  methods: {
    open(e) {
      this.item = e
      this.show = true

    },
    is_same(o, n) {
      if (Array.isArray(o) && Array.isArray(n)) {
        if (o.length !== n.length) {
          return false
        }
        for (let i = 0; i < o.length; i++) {
          if (!this.is_same(n[i], o[i])) {
            return false
          }
        }
        return true
      } else if (typeof o === "object" && typeof n === "object") {
        if (o && n && Object.keys(o).length !== Object.keys(n).length) {
          return false
        }
        for (let k in o) {
          if (!this.is_same(n[k], o[k])) {
            return false
          }
        }
        return true
      }
      return o === n
    }
  }
};
</script>
<style scoped>
.color-row {
  background-color: var(--color-sheet-container);
}
</style>
