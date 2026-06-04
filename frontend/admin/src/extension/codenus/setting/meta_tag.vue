<template>
  <div class="pa-5 text-end slider-slide br-md">
    <r-form>
      <r-text-area
        v-model="data"
      ></r-text-area>
      <r-btn
        :loading="loading"
        class="color-success-text mt-5"
        @click="send('meta_tag')"
        outlined
        >{{ $t("update") }}
      </r-btn>
    </r-form>
  </div>
</template>

<script>
import { setting } from "./mixin";

export default {
  name: "metaTag",
  mixins: [setting],
};
</script>

