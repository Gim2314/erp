<template>
  <div class="pa-5 text-end slider-slide br-md">
    <r-form>
      <r-text-input label="telegram" v-model="data.telegram"></r-text-input>
      <r-text-input label="instagram" v-model="data.instagram"></r-text-input>
      <r-text-input label="facebook" v-model="data.facebook"></r-text-input>
      <r-text-input label="youtube" v-model="data.youtube"></r-text-input>
      <r-text-input label="whatsapp" v-model="data.whatsapp"></r-text-input>
      <r-text-input label="tiktok" v-model="data.tiktok"></r-text-input>
      <r-text-input label="pinterest" v-model="data.pinterest"></r-text-input>
      <r-text-input label="twitter" v-model="data.twitter"></r-text-input>
      <r-text-input label="linkedin" v-model="data.linkedin"></r-text-input>
      <r-btn
        :loading="loading"
        class="color-success-text mt-5"
        @click="send('social_media')"
        outlined
        >{{ $t("update") }}
      </r-btn>
    </r-form>
  </div>
</template>

<script>
import { setting } from "./mixin";

export default {
  name: "socialMedia",
  mixins: [setting],
};
</script>

