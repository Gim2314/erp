export const setting = {
  props: {
    all: Object,
    name: String,
    modelValue: [Object, String],
    loading: Boolean,
    send: Function
  },
  computed: {
    data: {
      get: function() {
        return this.modelValue
      },
      set: function(newValue) {
        this.$emit('update:model-value', newValue)
      }
    }
  }
};
