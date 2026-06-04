<template>
  <div class="pa-5 menu-page">
    <r-btn :class="{'color-one':name==='admin'}" class="me-2" @click="getCat('admin')">
      {{ $t('admin') }}
    </r-btn>
    <r-btn :class="{'color-one':name==='user'}" class="me-2" @click="getCat('user')">
      {{ $t('user') }}
    </r-btn>
    <r-btn :class="{'color-one':name==='home'}" class="me-2" @click="getCat('home')">
      {{ $t('home') }}
    </r-btn>
    <r-nestable :key="key" v-model="categories" class="mt-10" editable>
      <template v-slot="{item}">
        <r-card class="mb-1 pa-2 full-width" outlined>
          <div v-if="!item.edit">
            <r-icon v-html="$r.icons.drag"></r-icon>
            <r-btn class="color-info-text" icon text @click="item.edit=true">
              <r-icon v-html="$r.icons.edit"></r-icon>
            </r-btn>
            <r-btn v-if="item.icon&&item.icon.length>0" icon text>
              <r-img :src="item.icon[0]" alt="icon" height="30" is-svg width="30"></r-img>
            </r-btn>
            <span class="title-2">
              {{ item['title_' + $r.lang] }}</span>

          </div>
          <r-row v-else>
            <r-col class="col-12 d-flex flex-row flex-wrap v-end">
              <r-btn class="color-info-text" icon text @click="delete item.edit">
                <r-icon v-html="$r.icons.edit"></r-icon>
              </r-btn>
              <r-text-input
                v-for="(lang,k) in $r.langs"
                :key="k"
                v-model="item['title_'+k]"
                :label="$t('title')+' ('+$t(k)+')'"
                :rules="['required']"
                class="me-1"></r-text-input>
            </r-col>
            <r-col class="col-12">
              <r-file-input v-model="item.icon" :label="$t('icon')" :size="1" accept="image/svg+xml"
                            upload-link="/storage/menu"></r-file-input>
            </r-col>
            <r-col class="col-12 d-flex flex-row flex-wrap v-baseline">
              <r-text-input
                :inputControlClass="{'color-error-menu':errors[item.id]}"
                :label="$t('to')"
                :model-value="try_str(item['to'])"
                class="me-1"
                @update:modelValue="try_json(item,$event)"></r-text-input>
              <r-text-input
                v-model="item['permission']"
                :label="$t('permission')"
                class="me-1"></r-text-input>
              <span>
                <r-switch-input v-model="item.active" :label="$t('active')"
                                class="mt-n1"></r-switch-input>
              </span>
            </r-col>
          </r-row>
        </r-card>
      </template>
      <template #form="{add,form}">
        <r-form v-model="valid" class="w-full">
          <r-row class="v-baseline">
            <r-col v-for="(lang,k) in $r.langs" :key="k" class="col-auto">
              <r-text-input
                v-model="form['title_'+k]"
                :label="$t('title')+' ('+$t(k)+')'" :rules="['required']"></r-text-input>
            </r-col>
            <r-col class="col-auto">
              <r-btn :disabled="!valid" class="color-success" icon @click="add">
                <r-icon v-html="$r.icons.plus"></r-icon>
              </r-btn>
            </r-col>
          </r-row>
        </r-form>

      </template>
    </r-nestable>
    <div class="text-end">
      <r-btn :loading="loading" class="color-success mt-3" @click="saveCat">{{ $t('send') }}</r-btn>
    </div>
  </div>
</template>

<script>
import RNestable from './nestable/index.vue'

export default {
  name: 'menu-app',
  components: { RNestable },
  data() {
    return {
      key: 0,
      valid: false,
      name: 'admin',
      loading: false,
      categories: [],
      errors: {}
    }
  },
  created() {
    this.getCat('admin')
  },
  methods: {
    try_str(to) {
      if (to) {
        return JSON.stringify(to)
      }
      return to
    },
    try_json(item, n) {
      try {
        this.errors[item.id] = false
        item['to'] = JSON.parse(n)
      } catch {
        this.errors[item.id] = true
      }
    },
    getCat(name) {
      this.name = name
      this.categories = []
      this.key++
      this.$axios.get('admin/menu/' + this.name).then(({ data }) => {
        this.categories = data
      })
    },
    saveCat() {
      this.loading = true
      this.$axios.post('admin/menu/' + this.name, {
        'list': this.categories
      }).finally(() => {
        this.loading = false
      })
    }
  }
}
</script>
<style lang="scss">
.menu-page {
  .full-width {
    width: 100%;
  }

  .color-error-menu {
    background-color: var(--color-error) !important;

    input {
      color: var(--color-on-error) !important;
      caret-color: var(--color-on-error) !important;
    }
  }
}
</style>
