<template>
  <r-container class="container-fluid">
    <r-table-crud
      :actions="[{ name: 'profile', color: 'info', icon: $r.icons.eye }]"
      @profile="call"
      link="admin/users"
    >
    </r-table-crud>

    <r-modal v-model="bottom_dialog" full-width position="bottom">
        <r-container class="container-fluid">
          <div class="color-info">
            <r-row>
              <r-col class="title-1 mx-2">{{ item.name }}</r-col>
            </r-row>
            <r-row>
              <r-col class="mx-2">{{ item.phone }}</r-col>
            </r-row>
          </div>
          <r-row class="h-end pa-2">
            <r-col class="mt-5 col-12">
              <r-select-input
                :items="roles"
                :label="$t('roles','renusify')"
                tags
                multiple
                just-value
                openToTop
                v-model="rolesSelect"
              >
              </r-select-input>
            </r-col>

            <r-btn @click.stop="save" class="ma-2" outlined rounded
              >{{ $t("update",'renusify') }}
            </r-btn>
          </r-row>
        </r-container>
    </r-modal>
  </r-container>
</template>

<script>
export default {
  name: "user",
  data() {
    return {
      loading: false,
      bottom_dialog: false,
      item: {
        _id: 0,
        name: "",
        phone: ""
      },
      roles: [],
      rolesSelect: []
    };
  },
  methods: {
    getRoles(_id) {
      this.$axios.get(`admin/users/${_id}/roles`).then(res => {
        this.rolesSelect = res.data.userRole;
        this.roles = res.data.allRoles;
        this.bottom_dialog = true;
      });
    },
    call(item) {
      this.item = item;
      this.getRoles(item._id);
    },
    save() {
      this.$axios
        .put("admin/user/roles/", {
          id: this.item._id,
          roles: this.rolesSelect
        })
        .then(() => {
          this.bottom_dialog = false;
        });
    }
  }
};
</script>
