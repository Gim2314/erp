<template>
  <div class="color-white pa-5 text-end slider-slide br-md">
    <r-switch-input v-model="isdark" :label="$t('dark')" class="mb-5"></r-switch-input>
    <r-form>
      <r-color-input v-model="one" :label="$t('color_one')" format="hex"></r-color-input>
      <r-color-input v-model="two" :label="$t('color_two')" format="hex"></r-color-input>
      <r-color-input v-model="three" :label="$t('color_three')" format="hex"></r-color-input>
      <r-btn
          :loading="loading"
          class="color-success-text my-5"
          @click="check"
          outlined
      >{{ $t("send") }}
      </r-btn>
    </r-form>
    <template v-for="(v,k) in data" :key="k">
      <div v-if="!k.startsWith('on-')" :style="{'background':v,color:data['on-'+k]}" class="px-5 pt-5 d-flex ltr"
           style="height: 100px;">
        <span>{{ k }} {{ v }}</span>
        <r-spacer></r-spacer>
        <r-btn icon @click="open(k)">
          <r-icon v-html="$r.icons.edit"></r-icon>
        </r-btn>
      </div>
    </template>
    <r-btn
        :loading="loading"
        class="color-success-text my-5"
        outlined
        @click="send('site_color')"
    >{{ $t("send") }}
    </r-btn>
    <r-modal v-model="show">
      <div class="pa-5">
        <r-color-input v-model="data[select]" :label="select" format="hex"></r-color-input>
        <r-color-input v-if="data['on-'+select]" v-model="data['on-'+select]" :label="'on-'+select"
                       format="hex"></r-color-input>
      </div>
    </r-modal>
  </div>
</template>

<script>
/* main projects @material/material-color-utilities*/
import {setting} from "./mixin";
import {argbFromHex, hexFromArgb} from "./color/string_utils";
import {Hct} from "./color/hct";
import {TonalPalette} from "./color/tonal_palette";

export default {
  name: "siteColor",
  mixins: [setting],
  data() {
    return {
      show: false,
      select: null,
      isdark: false,
      one: "#0000ff",
      two: "#4747ad",
      three: "#b01ca9",
    }
  },
  created() {
    this.isdark = this.$storage.get('is_dark', false)
    this.one = this.data['one']
    this.two = this.data['two']
    this.three = this.data['three']
  },
  methods: {
    open(k) {
      this.select = k
      this.show = true
    },
    light(core) {
      return {
        one: hexFromArgb(core.a1.tone(40)),
        "on-one": hexFromArgb(core.a1.tone(100)),
        "one-container": hexFromArgb(core.a1.tone(90)),
        "on-one-container": hexFromArgb(core.a1.tone(10)),
        two: hexFromArgb(core.a2.tone(40)),
        "on-two": hexFromArgb(core.a2.tone(100)),
        "two-container": hexFromArgb(core.a2.tone(90)),
        "on-two-container": hexFromArgb(core.a2.tone(10)),
        three: hexFromArgb(core.a3.tone(40)),
        "on-three": hexFromArgb(core.a3.tone(100)),
        "three-container": hexFromArgb(core.a3.tone(90)),
        "on-three-container": hexFromArgb(core.a3.tone(10)),
        error: hexFromArgb(core.error.tone(40)),
        "on-error": hexFromArgb(core.error.tone(100)),
        "error-container": hexFromArgb(core.error.tone(90)),
        "on-error-container": hexFromArgb(core.error.tone(10)),
        success: hexFromArgb(core.success.tone(40)),
        "on-success": hexFromArgb(core.success.tone(100)),
        "success-container": hexFromArgb(core.success.tone(90)),
        "on-success-container": hexFromArgb(core.success.tone(10)),
        warning: hexFromArgb(core.warning.tone(40)),
        "on-warning": hexFromArgb(core.warning.tone(100)),
        "warning-container": hexFromArgb(core.warning.tone(90)),
        "on-warning-container": hexFromArgb(core.warning.tone(10)),
        info: hexFromArgb(core.info.tone(40)),
        "on-info": hexFromArgb(core.info.tone(100)),
        "info-container": hexFromArgb(core.info.tone(90)),
        "on-info-container": hexFromArgb(core.info.tone(10)),
        sheet: hexFromArgb(core.n1.tone(99)),
        "on-sheet": hexFromArgb(core.n1.tone(10)),
        'on-sheet-2': hexFromArgb(core.n1.tone(30)),
        "sheet-low": hexFromArgb(core.n2.tone(90)),
        "on-sheet-low": hexFromArgb(core.n2.tone(30)),
        "sheet-dark": hexFromArgb(core.n1.tone(89)),
        "sheet-light": hexFromArgb(core.n1.tone(99)),
        "sheet-container-lowest": hexFromArgb(core.n1.tone(100)),
        "sheet-container-low": hexFromArgb(core.n1.tone(96)),
        "sheet-container": hexFromArgb(core.n1.tone(94)),
        "sheet-container-high": hexFromArgb(core.n1.tone(92)),
        "sheet-container-highest": hexFromArgb(core.n1.tone(90)),
        border: hexFromArgb(core.n2.tone(60)),
        'border-low': hexFromArgb(core.n2.tone(90)),
        overlay: hexFromArgb(core.n1.tone(30)) + '7f'
      };
    },
    dark(core) {
      return {
        one: hexFromArgb(core.a1.tone(80)),
        "on-one": hexFromArgb(core.a1.tone(20)),
        "one-container": hexFromArgb(core.a1.tone(30)),
        "on-one-ontainer": hexFromArgb(core.a1.tone(90)),
        two: hexFromArgb(core.a2.tone(80)),
        "on-two": hexFromArgb(core.a2.tone(20)),
        "two-container": hexFromArgb(core.a2.tone(30)),
        "on-two-container": hexFromArgb(core.a2.tone(90)),
        three: hexFromArgb(core.a3.tone(80)),
        "on-three": hexFromArgb(core.a3.tone(20)),
        "three-container": hexFromArgb(core.a3.tone(30)),
        "on-three-container": hexFromArgb(core.a3.tone(90)),
        error: hexFromArgb(core.error.tone(80)),
        "on-error": hexFromArgb(core.error.tone(20)),
        "error-container": hexFromArgb(core.error.tone(30)),
        "on-error-container": hexFromArgb(core.error.tone(90)),
        success: hexFromArgb(core.success.tone(80)),
        "on-success": hexFromArgb(core.success.tone(20)),
        "success-container": hexFromArgb(core.success.tone(30)),
        "on-success-container": hexFromArgb(core.success.tone(90)),
        warning: hexFromArgb(core.warning.tone(80)),
        "on-warning": hexFromArgb(core.warning.tone(20)),
        "warning-container": hexFromArgb(core.warning.tone(30)),
        "on-warning-container": hexFromArgb(core.warning.tone(90)),
        info: hexFromArgb(core.info.tone(80)),
        "on-info": hexFromArgb(core.info.tone(20)),
        "info-container": hexFromArgb(core.info.tone(30)),
        "on-info-container": hexFromArgb(core.info.tone(90)),
        sheet: hexFromArgb(core.n1.tone(6)),
        "on-sheet": hexFromArgb(core.n1.tone(90)),
        'on-sheet-2': hexFromArgb(core.n1.tone(70)),
        "sheet-low": hexFromArgb(core.n2.tone(30)),
        "on-sheet-low": hexFromArgb(core.n2.tone(90)),
        "sheet-dark": hexFromArgb(core.n1.tone(4)),
        "sheet-light": hexFromArgb(core.n1.tone(24)),
        "sheet-container-lowest": hexFromArgb(core.n1.tone(4)),
        "sheet-container-low": hexFromArgb(core.n1.tone(10)),
        "sheet-container": hexFromArgb(core.n1.tone(12)),
        "sheet-container-high": hexFromArgb(core.n1.tone(17)),
        "sheet-container-highest": hexFromArgb(core.n1.tone(24)),
        border: hexFromArgb(core.n2.tone(40)),
        'border-low': hexFromArgb(core.n2.tone(10)),
        overlay: hexFromArgb(core.n1.tone(70)) + '7f'
      };
    },
    get() {
      const hct1 = Hct.fromInt(argbFromHex(this.one));
      const hct2 = Hct.fromInt(argbFromHex(this.two));
      const hct3 = Hct.fromInt(argbFromHex(this.three));
      const hue = hct1.hue;
      const chroma = hct1.chroma;
      const hue2 = hct2.hue;
      const chroma2 = hct2.chroma;
      const hue3 = hct3.hue;
      const chroma3 = hct3.chroma;
      let core = {};
      core.a1 = TonalPalette.fromHueAndChroma(hue, Math.max(48, chroma));
      core.a2 = TonalPalette.fromHueAndChroma(hue2, Math.max(48, chroma2));
      core.a3 = TonalPalette.fromHueAndChroma(hue3, Math.max(48, chroma3));
      core.n1 = TonalPalette.fromHueAndChroma(hue, 4);//sheet
      core.n2 = TonalPalette.fromHueAndChroma(hue, 8);//sheet low
      core.error = TonalPalette.fromHueAndChroma(25, 84);
      core.warning = TonalPalette.fromHueAndChroma(80, 84);
      core.success = TonalPalette.fromHueAndChroma(140, 84);
      core.info = TonalPalette.fromHueAndChroma(250, 84);
      this.$storage.set('is_dark', this.isdark)
      if (this.isdark) {
        return this.dark(core);
      }
      return this.light(core)
    },
    check() {
      this.data = this.get()
      this.send('site_color')
    }
  }
};
</script>
