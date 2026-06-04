<template>
  <r-container class="container-fluid site-settings">
    <r-row>
      <r-col class="col-12 md-3">
        <r-container class="settings-menu sheet br-md">
          <div
            :style="{
              top: select * 60 + 10 + 'px',
            }"
            class="item-border br-md"
          ></div>
          <r-row
            v-for="(menu, i) in menus"
            :key="i"
            :class="{
              'settings-menu-item-active': select === i,
            }"
            class="settings-menu-item h-space-between v-center ps-3 pe-2 cursor-pointer"
            flat
            @click="select = i"
          >
            {{ $t(menu.name) }}
            <r-icon v-html="$r.icons.chevron_right"></r-icon>
          </r-row>
        </r-container>
      </r-col>
      <r-col v-if="data_loaded" class="col-12 md-9 settings-slider">
        <component
          :is="load(item)"
          v-for="(item,i) in menus"
          :key="i"
          v-model="all[item.name].value"
          :all="all"
          :class="{ 'slide-active': menus[select].name === item.name }"
          :loading="loading"
          :name="item.name"
          :send="send"
        ></component>

      </r-col>
    </r-row>
  </r-container>
</template>

<script>
const modules = import.meta.glob('./*.vue')
import { defineAsyncComponent } from 'vue'
import form_creator from './form_creator.vue'

export default {
  name: 'siteSetting',
  data() {
    return {
      menus: [],
      all: {},
      select: 0,
      data_loaded: false,
      loading: false
    }
  },
  created() {
    this.get()
  },
  methods: {
    load(item) {
      const modulePath = `./${item.name}.vue`

      if (!modules[modulePath]) {
        return form_creator
      }

      return defineAsyncComponent({
        loader: () => modules[modulePath](),
        errorComponent: form_creator
      })
    },
    get() {
      this.$axios.get('/admin/settings').then(({ data }) => {
        for (let i = 0; i < data.length; i++) {
          this.all[data[i].name] = data[i]
          this.menus.push({ 'name': data[i].name, 'path': data[i].path })
        }
        this.data_loaded = true
      })
    },
    send(name) {
      this.loading = true
      this.$axios
        .post('/admin/settings', {
          name: name,
          value: this.all[name].value
        })
        .finally(() => {
          this.loading = false
        })
    }
  }
}
</script>
<style lang="scss">
@use "renusify/style/variables/base" as var;
@use "renusify/style/mixins" as mx;

$home-menu-item-height: 60px;
$link-color: var(--color-link);
.site-settings {
  .settings-menu {
    position: relative;
    z-index: 2;

    &-item {
      height: $home-menu-item-height;

      &-active {
        color: $link-color;
      }
    }

    .item-border {
      transition: 0.5s all ease-in-out;
      position: absolute;
      width: 96%;
      left: 2%;
      height: $home-menu-item-height;
      border: 1px solid $link-color !important;
    }
  }

  .settings-slider {
    position: relative;
    overflow: auto;
    height: calc(100vh - 80px);

    .slider-slide {
      transition: 0.7s all ease-in-out;
      opacity: 0;
      top: 2%;
      position: absolute;
      width: 98%;
      z-index: 1;
      @include mx.rtl() {
        right: -50px;
      }
      @include mx.ltr() {
        left: -50px;
      }

      .#{var.$prefix}form {
        position: relative;
        z-index: 3;
      }
    }

    .slide-active {
      opacity: 1;
      z-index: 2;
      @include mx.rtl() {
        right: 0;
      }
      @include mx.ltr() {
        left: 0;
      }
    }
  }
}
</style>
