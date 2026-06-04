<template>
  <r-container class="container-fluid">
    <r-modal v-model="dialog" full-width position="bottom">
      <r-form>
          <r-container class="container-fluid">
            <subscribe-role v-for="(collection,key) in collections_list" :key="key" :collection="collection"
                            :role-id="item._id"></subscribe-role>
            <div class="pa-2">
              <r-select-input
                  :items="permissions"
                  :label="$t('role_permissions','renusify')"
                  tags
                  multiple
                  just-value
                  v-model="permissionsSelect"
              >
              </r-select-input>
            </div>
            <div style="height: 300px"></div>
            <div class="text-end">
              <r-btn @click.stop="dialog = false" class="color-error-text" text
              >{{ $t("cancel", 'renusify') }}
              </r-btn>
              <r-btn
                  :loading="loading"
                  @click.stop="save"
                  class="color-info-text"
                  text
              >
                {{ $t("send", 'renusify') }}
              </r-btn>
            </div>
          </r-container>
      </r-form>
    </r-modal>

    <r-table-crud
      :actions="[{ name: 'permission', color: 'info', icon: $r.icons.eye }]"
      @permission="call"
      link="admin/roles"
    >
    </r-table-crud>
  </r-container>
</template>

<script>
import SubscribeRole from './subscribeRole.vue'
export default {
  name: "base-roles",
  components: {SubscribeRole},
  props: {
    collections: String
  },
  data() {
    return {
      permissions: [],
      permissionsSelect: [],
      dialog: false,
      loading: false,
      item: {}
    };
  },
  computed: {
    collections_list() {
      if (this.collections) {
        return this.collections.split(',')
      }
      return []
    }
  },
  methods: {
    getPermissions(name) {
      this.$axios.get(`admin/roles/${name}/permissions`).then(res => {
        this.permissionsSelect = res.data.rolePermissions;
        this.permissions = res.data.allPermissions;
        this.dialog = true;
      });
    },
    call(item) {
      this.item = item;
      this.getPermissions(item.name);
    },
    save() {
      this.$axios
        .post("admin/roles/permissions/", {
          name: this.item.name,
          permissions: this.permissionsSelect
        })
        .then(
          () => {
            this.dialog = false;
          },
          () => {
            this.dialog = false;
          }
        );
    }
  }
};
</script>
