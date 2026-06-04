<template>
  <div class="pa-5 text-end slider-slide br-md">
    <r-form>
      <r-text-input :label="$t('name')" v-model="data.name"></r-text-input>
      <r-text-input :label="$t('description')" v-model="data.description" :rules="['max_len:255']"></r-text-input>
      <r-select-input
          :label="$t('lang')"
          v-model="data.lang"
          :items="list_langs"
          just-value
      ></r-select-input>
      <r-switch-input class="mt-5" :label="$t('rtl')" v-model="data.rtl"></r-switch-input>
      <r-file-input
          class="mt-10"
          :label="$t('logo_3_1')"
          v-model="data.logo"
          uploadLink="/storage/site"
          :size="1"
          accept="image/*"
          :w-p-h="3"
      ></r-file-input>
      <r-file-input
          class="mt-5"
          :label="$t('logo_min')"
          v-model="data.logo_min"
          uploadLink="/storage/site"
          :size="1"
          accept="image/png"
          :w-p-h="1"
      ></r-file-input>
      <div v-for="(lang,i) in list_langs" :key="i">
        <r-file-input
            class="mt-5"
            :label="$t('font')+' '+$t(lang.value)+' (.woff,.woff2)'"
            v-model="data.fonts[lang.value]"
            uploadLink="/storage/site"
            :size="2"
            accept=".woff,.woff2"
        ></r-file-input>
      </div>
      <r-btn
          :loading="loading"
          class="color-success-text mt-5"
          @click="send('site_default')"
          outlined
      >{{ $t("send") }}
      </r-btn>
    </r-form>
  </div>
</template>

<script>
import {setting} from "./mixin";

export default {
  name: "siteDefault",
  mixins: [setting],
  computed: {
    list_langs() {
      let r = []
      for (let key in this.all.translates.value.langs) {
        r.push({
          value: key,
          name: this.$t(key), rtl: this.all.translates.value.langs[key]['rtl']
        })
      }

      return r
    },
  },
};
</script>

