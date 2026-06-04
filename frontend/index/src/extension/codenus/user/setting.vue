<template>
  <r-container>
    <r-row>
      <r-col class="col-6 text-center">{{ $t("language", 'renusify') }}</r-col>
      <r-col class="col-6">
        <lang-select></lang-select>
      </r-col>
    </r-row>
    <r-row>
      <r-col class="col-6 text-center">{{ $t("logout", 'renusify') }}</r-col>
      <r-col class="col-6">
        <r-btn @click.prevent="logout" icon v-if="$r.store.user.login">
          <r-icon v-html="$r.icons.logout"></r-icon>
        </r-btn>
      </r-col>
      <r-col class="col-6 text-center">{{ $t("devices", 'renusify') }}</r-col>
      <r-col class="col-6">
        <div v-for="(d,i) in devices" :key="i" class="pa-3" :class="{'color-success':d.token===current_token}">
          <div class="d-flex h-space-between"><span>{{ login_date(d.crt) }}</span><span>{{ d.ip }}-{{d.country}}</span></div>
          <div class="ltr">{{ d.agn.os.family }} {{ d.agn.os.major }} | {{ d.agn.agent.family }} {{ d.agn.agent.major }}</div>
          <div class="d-flex h-space-between"><span>{{ d.roles }}</span>
            <r-btn-confirm icon text class="color-error-text" @click="del(d.token)">
              <r-icon v-html="$r.icons.delete"></r-icon>
            </r-btn-confirm>
          </div>
          <r-divider class="my-3"></r-divider>
        </div>
      </r-col>
    </r-row>
  </r-container>
</template>

<script>
import LangSelect from '@/components/codenus/translate/langSelect.vue'

export default {
  name: "setting",
  components: {LangSelect},
  data() {
    return {
      devices: []
    };
  },
  created() {
    if (!this.$r.icons.logout) {
      this.$r.icons.logout = '<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" width="24" height="24" preserveAspectRatio="xMidYMid meet" viewBox="0 0 24 24"><path fill="currentColor" d="m16.56 5.44l-1.45 1.45A5.969 5.969 0 0 1 18 12a6 6 0 0 1-6 6a6 6 0 0 1-6-6c0-2.17 1.16-4.06 2.88-5.12L7.44 5.44A7.961 7.961 0 0 0 4 12a8 8 0 0 0 8 8a8 8 0 0 0 8-8c0-2.72-1.36-5.12-3.44-6.56M13 3h-2v10h2"/></svg>'
    }
    this.get_devices()
  },
  computed:{
    current_token(){
      return this.$storage.get("auth.token")
    }
  },
  methods: {
    del(t){
      this.$axios.get(`user/device_logout/${t}`).then(()=>{
        this.get_devices()
      })
    },
    login_date(s){
      let d=new Date(s)
      d= d.getTime()
      d+=this.$helper.ifHas(this.$dateTime,0,'langs',this.$r.lang,'time_zone_offset')*60000
      return this.$d(new Date(d))
    },
    get_devices() {
      this.$axios.get('user/devices').then(({data}) => {
        this.devices = data
      })
    },
    logout() {
      this.$axios.post("/user/logout")
      this.$storage.remove("user_login");
      this.$storage.remove("auth.token");
      window.location="/"
    }
  }
};
</script>
