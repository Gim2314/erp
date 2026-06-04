<template>
  <div class="pa-5 text-end slider-slide br-md">
    <r-form>
      <r-json-input
        v-model="data"
        :disableEditKey="true"
        :disableAdd="true"
        :disableDel="true"
      ></r-json-input>
      <r-btn
        :loading="loading"
        class="color-success-text mt-5"
        @click="send(name)"
        outlined
      >{{ $t('update') }}
      </r-btn>
    </r-form>
  </div>
</template>

<script>

export default {
  name: 'form_creator',
  props: {
    all: Object,
    name: String,
    modelValue: Object,
    loading: Boolean,
    send: Function,
  },
  computed: {
    data: {
      get: function () {
        return this.modelValue;
      },
      set: function (newValue) {
        this.$emit("update:model-value", newValue);
      },
    },
  },
};
</script>

