<template>
    <r-container>
        <r-infinite url="/admin/activities/trash">
            <template v-slot="props">
                <r-container>
                    <r-card v-for="(item,i) in props.items"
                            :key="i" class="my-2">
                        <r-row class="color-info no-gutters">
                            <r-col class="col-6">
                                <div class="pa-2">
                                    {{item.collection}}
                                    <br>
                                    <span>
                                    {{$t('user_id')}}:{{item.user_id}}
                                </span>
                                </div>
                            </r-col>
                            <r-col class="col-6 text-end">
                                <div class="pa-2">
                                    {{$d(new Date(item.created_at))}}
                                    <r-btn :loading="loading===item._id" icon class="color-error"
                                           @click.prevent="restore(item._id,props.items,i)">
                                        <r-icon v-html="$r.icons.restore"></r-icon>
                                    </r-btn>
                                </div>
                            </r-col>
                        </r-row>
                        <r-row class="no-gutters">
                            <r-col class="col-12" v-for="(input ,i) in item.old" :key="i">
                                <div class="pa-2">{{$t(i)}}:{{input}}</div>
                            </r-col>
                        </r-row>
                    </r-card>
                </r-container>
            </template>
        </r-infinite>
    </r-container>
</template>

<script>
    export default {
        name: "trash",
        data() {
            return {
                loading: null
            }
        },
        created(){
          if(!this.$r.icons.restore){
             this.$r.icons.restore='<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" width="24" height="24" preserveAspectRatio="xMidYMid meet" viewBox="0 0 24 24"><path fill="currentColor" d="M13 3a9 9 0 0 0-9 9H1l3.89 3.89l.07.14L9 12H6a7 7 0 0 1 7-7a7 7 0 0 1 7 7a7 7 0 0 1-7 7c-1.93 0-3.68-.79-4.94-2.06l-1.42 1.42A8.896 8.896 0 0 0 13 21a9 9 0 0 0 9-9a9 9 0 0 0-9-9Z"/></svg>'
          }
        },
        methods: {
            restore(id, items, i) {
                this.loading = id
                this.$axios.post('/admin/activities/restore/' + id).then(() => {
                    items = items.splice(i, 1)
                    this.loading = null
                }, () => {
                    this.loading = null
                })
            }
        }
    }
</script>

