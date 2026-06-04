<template>
  <div class="login-page">
    <!-- Animated Background -->
    <div class="animated-bg">
      <div class="floating-shapes">
        <div class="shape shape-1"></div>
        <div class="shape shape-2"></div>
        <div class="shape shape-3"></div>
        <div class="shape shape-4"></div>
      </div>
    </div>

    <!-- Login Container -->
    <div class="login-container" v-if="show">
      <!-- Glass Card -->
      <div class="glass-card">
        <!-- Header Section -->
        <div class="login-header">
          <div class="logo-wrapper">
            <div class="logo-glow">
              <img :src="`/pwa/logo?h=100`" alt="Logo" class="logo" width="100" height="100" />
            </div>
          </div>
          <h1 class="main-title title-1">{{ $t('login_welcome_back') }}</h1>
          <p class="title-3">{{ $t('login_sign_to_continue') }}</p>
        </div>

        <!-- Login Type Selector -->
        <div class="login-type-selector" v-if="hasTabBasedLogins">
          <div class="type-tabs flex-wrap">
            <button
              v-for="tab in availableTabs"
              :key="tab.value"
              :class="['type-tab', { active: type === tab.value }]"
              @click="typeto(tab.value)"
            >
              <span v-html="tab.icon" class="tab-icon"></span>
              <span>{{ $t('login_' + tab.label) }}</span>
            </button>
          </div>
        </div>

        <!-- Form Section -->
        <div class="form-section">
          <!-- Email Login -->
          <transition name="scale" mode="out-in">
            <div v-if="types.includes('email_login') && type === 'email'" key="email"
                 class="login-form">
              <r-form v-model="valid">
                <div class="input-group">
                  <div class="input-wrapper">
                    <r-text-input
                      v-model="info.email"
                      :label="$t('login_email')"
                      :readonly="sent"
                      :rules="['required','email']"
                      outlined
                      rounded
                      class="modern-input">
                    </r-text-input>
                  </div>
                </div>

                <transition name="slide-down">
                  <div v-if="sent" class="input-group">
                    <div class="input-wrapper">
                      <r-mask-input
                        v-model="info.code"
                        :label="$t('login_activation_code')"
                        mask="N N N N N N"
                        outlined
                        rounded
                        required
                        class="modern-input">
                      </r-mask-input>
                    </div>

                    <div class="checkbox-wrapper">
                      <r-checkbox-input
                        v-model="info.agree"
                        :rules="['required']"
                        class="modern-checkbox">
                        <template #label>
                          <span class="checkbox-label">
                            <a href="#" @click.prevent.stop="go_law"
                               class="link">{{ $t('login_agree_laws') }}</a>
                          </span>
                        </template>
                      </r-checkbox-input>
                    </div>
                  </div>
                </transition>

                <div class="button-group">
                  <r-btn v-if="!sent"
                         :disabled="!valid"
                         :loading="loading"
                         block
                         size="xl"
                         rounded
                         class=" gradient-btn"
                         @click="send('mail')">
                    <span>{{ $t('login_sign_in') }}</span>
                    <span v-html="arrowForwardIcon" class="ms-2"></span>
                  </r-btn>

                  <div v-else class="sent-buttons">
                    <r-btn
                      :disabled="!valid"
                      :loading="loading"
                      block
                      size="xl"
                      rounded
                      class=" gradient-btn mb-3"
                      @click="send_code('mail')">
                      <span>{{ $t('login_verify_code') }}</span>
                      <span v-html="checkIcon" class="ms-2"></span>
                    </r-btn>

                    <!-- Countdown Button - Replaced r-count-down -->
                    <r-btn
                      :disabled="DisableResendBtn"
                      :loading="loading"
                      block
                      outlined
                      rounded
                      class="color-info-text"
                      @click="send('mail')">
                      <span v-html="refreshIcon" class="me-2"></span>
                      <span>{{ countdownDisplay }}</span>
                    </r-btn>

                    <r-btn
                      block
                      text
                      rounded
                      outlined
                      class="mt-2"
                      @click="sent=false">
                      <span v-html="editIcon" class="me-2"></span>
                      <span>{{ $t('login_change_email') }}</span>
                    </r-btn>
                  </div>
                </div>
              </r-form>
            </div>

          <!-- Phone Login -->
            <div v-else-if="types.includes('phone_login') && type === 'phone'" key="phone"
                 class="login-form">
              <r-form v-model="valid">
                <div class="input-group">
                  <div class="input-wrapper">
                    <r-tel-input
                      v-model="info.phone"
                      :label="$t('login_phone')"
                      :readonly="sent"
                      defaultCountry="IR"
                      required
                      select
                      outlined
                      rounded
                      class="modern-input">
                    </r-tel-input>
                  </div>
                </div>

                <transition name="slide-down">
                  <div v-if="sent" class="input-group">
                    <div class="input-wrapper">
                      <r-mask-input
                        v-model="info.code"
                        :label="$t('login_activation_code')"
                        mask="N N N N N N"
                        outlined
                        rounded
                        required
                        class="modern-input">
                      </r-mask-input>
                    </div>

                    <div class="checkbox-wrapper">
                      <r-checkbox-input
                        v-model="info.agree"
                        :rules="['required']"
                        class="modern-checkbox">
                        <template #label>
                          <span class="checkbox-label">
                            <a href="#" @click.prevent.stop="go_law"
                               class="link">{{ $t('login_agree_laws') }}</a>
                          </span>
                        </template>
                      </r-checkbox-input>
                    </div>
                  </div>
                </transition>

                <div class="button-group">
                  <r-btn v-if="!sent"
                         :disabled="!valid"
                         :loading="loading"
                         block
                         size="xl"
                         rounded
                         class=" gradient-btn"
                         @click="send('phone')">
                    <span>{{ $t('login_sign_in') }}</span>
                    <span v-html="arrowForwardIcon" class="ms-2"></span>
                  </r-btn>

                  <div v-else class="sent-buttons">
                    <r-btn
                      :disabled="!valid"
                      :loading="loading"
                      block
                      size="xl"
                      rounded
                      class=" gradient-btn mb-3"
                      @click="send_code('phone')">
                      <span>{{ $t('login_verify_code') }}</span>
                      <span v-html="checkIcon" class="ms-2"></span>
                    </r-btn>

                    <!-- Countdown Button - Replaced r-count-down -->
                    <r-btn
                      :disabled="DisableResendBtn"
                      :loading="loading"
                      block
                      outlined
                      rounded
                      class="color-info-text"
                      @click="send('phone')">
                      <span v-html="refreshIcon" class="me-2"></span>
                      <span>{{ countdownDisplay }}</span>
                    </r-btn>

                    <r-btn
                      block
                      text
                      rounded
                      outlined
                      class=" mt-2"
                      @click="sent=false">
                      <span v-html="editIcon" class="me-2"></span>
                      <span>{{ $t('login_change_Phone') }}</span>
                    </r-btn>
                  </div>
                </div>
              </r-form>
            </div>


          <!-- Telegram Login -->
            <div v-else-if="types.includes('telegram_login') && type === 'telegram'" key="telegram"
                 class="login-form">
              <div class="info-card telegram-info">
                <div class="info-icon">
                  <span v-html="infoIcon" class="svg-icon-24"></span>
                </div>
                <div class="info-text">
                  {{ $t('login_telegram_help') }}
                </div>
              </div>

              <r-form v-model="valid">
                <div class="input-group">
                  <div class="input-wrapper">
                    <r-tel-input
                      v-model="info.phone"
                      :label="$t('login_phone')"
                      :readonly="sent"
                      defaultCountry="IR"
                      required
                      select
                      outlined
                      rounded
                      class="modern-input">
                    </r-tel-input>
                  </div>
                </div>

                <transition name="slide-down">
                  <div v-if="sent" class="input-group">
                    <div class="input-wrapper">
                      <r-mask-input
                        v-model="info.code"
                        :label="$t('login_activation_code')"
                        mask="N N N N N N"
                        outlined
                        rounded
                        required
                        class="modern-input">
                      </r-mask-input>
                    </div>

                    <div class="checkbox-wrapper">
                      <r-checkbox-input
                        v-model="info.agree"
                        :rules="['required']"
                        class="modern-checkbox">
                        <template #label>
                          <span class="checkbox-label">
                            <a href="#" @click.prevent.stop="go_law"
                               class="link">{{ $t('login_agree_laws') }}</a>
                          </span>
                        </template>
                      </r-checkbox-input>
                    </div>
                  </div>
                </transition>

                <div class="button-group">
                  <r-btn v-if="!sent"
                         :disabled="!valid"
                         :loading="loading"
                         block
                         size="xl"
                         rounded
                         class=" gradient-btn telegram-btn"
                         @click="send('telegram')">
                    <span v-html="sendIcon" class="me-2"></span>
                    <span>{{ $t('login_send_via_telegram') }}</span>
                  </r-btn>

                  <div v-else class="sent-buttons">
                    <r-btn
                      :disabled="!valid"
                      :loading="loading"
                      block
                      size="xl"
                      rounded
                      class="gradient-btn mb-3"
                      @click="send_code('telegram')">
                      <span>{{ $t('login_verify_code') }}</span>
                      <span v-html="checkIcon" class="ms-2"></span>
                    </r-btn>

                    <!-- Countdown Button - Replaced r-count-down -->
                    <r-btn
                      :disabled="DisableResendBtn"
                      :loading="loading"
                      block
                      rounded
                      outlined
                      class="color-info-text"
                      @click="send('telegram')">
                      <span v-html="refreshIcon" class="me-2"></span>
                      <span>{{ countdownDisplay }}</span>
                    </r-btn>

                    <r-btn
                      block
                      rounded
                      outlined
                      class=" mt-2"
                      @click="sent=false">
                      <span v-html="editIcon" class="me-2"></span>
                      <span>{{ $t('login_change_phone') }}</span>
                    </r-btn>
                  </div>
                </div>
              </r-form>
            </div>


          <!-- Password Login -->
            <div v-else-if="types.includes('password_login') && type === 'password'" key="password"
                 class="login-form">
              <r-form v-model="valid">
                <div class="input-group">
                  <div class="input-wrapper">
                    <r-text-input
                      v-model="info.username"
                      :label="$t('login_username')"
                      :readonly="sent"
                      :rules="['required']"
                      outlined
                      rounded
                      class="modern-input">
                    </r-text-input>
                  </div>
                </div>

                <div class="input-group">
                  <div class="input-wrapper">
                    <r-password-input
                      v-model="info.password"
                      :label="$t('login_password')"
                      :rules="['required']"
                      outlined
                      rounded
                      hideRequirements
                      :minLength="2"
                      class="modern-input">
                    </r-password-input>
                  </div>
                </div>

                <div class="checkbox-wrapper">
                  <r-checkbox-input
                    v-model="info.agree"
                    :rules="['required']"
                    class="modern-checkbox">
                    <template #label>
                          <span class="checkbox-label">
                            <a href="#" @click.prevent.stop="go_law"
                               class="link">{{ $t('login_agree_laws') }}</a>
                          </span>
                    </template>
                  </r-checkbox-input>
                </div>

                <div class="button-group">
                  <r-btn
                    :disabled="!valid"
                    :loading="loading"
                    block
                    size="xl"
                    rounded
                    class="gradient-btn"
                    @click="send('password')">
                    <span>{{ $t('login_sign_in') }}</span>
                    <span v-html="arrowForwardIcon" class="ms-2"></span>
                  </r-btn>
                </div>
              </r-form>
            </div>
          </transition>
        </div>

        <!-- Divider -->
        <div v-if="hasTabBasedLogins && hasSocialLogins" class="divider-section">
          <div class="divider">
            <span>{{ $t('login_or') }}</span>
          </div>
        </div>

        <!-- Social Login -->
        <div v-if="hasSocialLogins" class="social-section">

          <r-btn v-if="types.includes('github_login')" block class="my-2"
                 href="/api/user/social-login/github" outlined>
            {{ $t('login_github') }}
          </r-btn>
          <r-btn v-if="types.includes('google_login')" block class="my-2 color-error-text"
                 href="/api/user/social-login/google"
                 outlined>
            {{ $t('login_google') }}
          </r-btn>
          <r-btn v-if="types.includes('microsoft_login')" block class="my-2 color-info-text"
                 href="/api/user/social-login/microsoft"
                 outlined>
            {{ $t('login_microsoft') }}
          </r-btn>
          <r-btn v-if="types.includes('w3k_me_login')" block class="my-2 color-success-text"
                 href="/api/user/social-login/w3k_me"
                 outlined>
            {{ $t('login_w3k_me') }}
          </r-btn>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'login',
  props: {
    redirect: {
      type: String,
      default: 'base'
    }
  },
  data() {
    return {
      type: 'email',
      types: [],
      show: false,
      DisableResendBtn: true,
      countTime: 2 * 60 * 1000, // 2 minutes in milliseconds
      loading: false,
      valid: false,
      sent: false,
      info: {},
      countdownInterval: null,
      remainingTime: 0,
      // SVG Icons
      arrowForwardIcon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/></svg>',
      checkIcon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg>',
      refreshIcon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/></svg>',
      editIcon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg>',
      infoIcon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"><path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/></svg>',
      sendIcon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>'
    }
  },
  computed: {
    hasTabBasedLogins() {
      return this.types.some(type =>
        ['email_login', 'phone_login', 'telegram_login', 'password_login'].includes(type)
      )
    },
    hasSocialLogins() {
      return this.types.some(type =>
        ['github_login', 'google_login', 'microsoft_login', 'w3k_me_login'].includes(type)
      )
    },
    availableTabs() {
      const tabs = []
      if (this.types.includes('email_login')) {
        tabs.push({
          value: 'email',
          label: 'Email',
          icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M20 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z"/></svg>'
        })
      }
      if (this.types.includes('phone_login')) {
        tabs.push({
          value: 'phone',
          label: 'Phone',
          icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"/></svg>'
        })
      }
      if (this.types.includes('telegram_login')) {
        tabs.push({
          value: 'telegram',
          label: 'Telegram',
          icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.56c-.21 2.26-1.12 7.73-1.58 10.26-.2 1.08-.58 1.44-.95 1.47-.81.07-1.42-.53-2.21-1.04-1.23-.8-1.92-1.3-3.11-2.08-1.38-.88-.49-1.37.3-2.16.21-.21 3.77-3.45 3.84-3.74.01-.04.01-.18-.07-.26s-.2-.05-.29-.03c-.12.03-2.09 1.33-5.91 3.91-.56.38-1.06.57-1.52.56-.5-.01-1.46-.28-2.18-.51-.88-.28-1.57-.43-1.51-.91.03-.25.38-.51 1.04-.78 4.07-1.77 6.79-2.94 8.15-3.51 3.88-1.61 4.68-1.89 5.2-1.9.12 0 .37.03.53.17.14.12.18.28.2.44-.01.06 0 .23-.02.36z"/></svg>'
        })
      }
      if (this.types.includes('password_login')) {
        tabs.push({
          value: 'password',
          label: 'Password',
          icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z"/></svg>'
        })
      }
      return tabs
    },
    countdownDisplay() {
      if (!this.DisableResendBtn) {
        return this.$t(['login_resend_code',[0]])
      }

      const minutes = Math.floor(this.remainingTime / 60000)
      const seconds = Math.floor((this.remainingTime % 60000) / 1000)

      const formattedMinutes = minutes.toString().padStart(2, '0')
      const formattedSeconds = seconds.toString().padStart(2, '0')

      return this.$t(['login_resend_code', [`${formattedMinutes}:${formattedSeconds}`]])
    }
  },
  created() {
    this.$axios.get('user/login/types').then(({ data }) => {
      this.types = data
      data.forEach((item) => {
        if (item === 'email_login') {
          this.type = 'email'
        } else if (item === 'phone_login') {
          this.type = 'phone'
        } else {
          this.type = 'password'
        }
      })
      this.show = true
    })
    if (this.$route.query.token) {
      this.$storage.set('auth.token', this.$route.query.token)
      this.$axios.get('user', { headers: { 'authorization': this.$route.query.token } }).then(({ data }) => {
        this.$r.store.user = {
          login: data.login,
          info: data.info
        }
        this.go()
      })
    }
  },
  beforeUnmount() {
    this.clearCountdown()
  },
  methods: {
    go_law() {
      window.open('/home/law', '_blank')
    },
    go() {
      this.info = {}
      if (
        this.$storage.has('url.intended') &&
        this.$storage.get('url.intended') !== '/login'
      ) {
        this.$router.push({ path: this.$storage.pull('url.intended') })
      } else {
        this.$router.push({ name: this.redirect })
      }
    },
    save(data) {
      this.$storage.set('auth.token', data.token)
      this.$r.store.user = {
        login: data.login,
        info: data.info
      }
      this.$emit('success', true)
      this.go()
    },
    typeto(name) {
      if (this.type !== name) {
        this.sent = false
        this.type = name
        this.info = {}
        this.clearCountdown()
      }
    },
    send(name) {
      this.loading = true
      this.$axios.post('user/login/' + name, this.info).then(({ data }) => {
        this.sent = true
        this.DisableResendBtn = true
        this.startCountdown()
        if (data.login) {
          this.save(data)
        }
      }).finally(() => {
        this.loading = false
      })
    },
    send_code(name) {
      this.loading = true
      this.$axios.post('user/login-code/' + name, this.info).then(({ data }) => {
        if (data.login) {
          this.save(data)
        }
      }).finally(() => {
        this.loading = false
      })
    },
    startCountdown() {
      this.clearCountdown()
      this.remainingTime = this.countTime

      this.countdownInterval = setInterval(() => {
        this.remainingTime -= 1000

        if (this.remainingTime <= 0) {
          this.clearCountdown()
          this.DisableResendBtn = false
        }
      }, 1000)
    },
    clearCountdown() {
      if (this.countdownInterval) {
        clearInterval(this.countdownInterval)
        this.countdownInterval = null
      }
    }
  }
}
</script>


<style lang="scss">
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, var(--color-one) 0%, var(--color-one-container) 100%);


  .animated-bg {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 0;
  }

  .floating-shapes {
    position: absolute;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }

  .shape {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(5px);
    animation: float 20s infinite ease-in-out;
  }

  .shape-1 {
    width: 300px;
    height: 300px;
    top: -150px;
    right: -150px;
    animation-delay: 0s;
  }

  .shape-2 {
    width: 200px;
    height: 200px;
    bottom: -100px;
    left: -100px;
    animation-delay: 5s;
  }

  .shape-3 {
    width: 150px;
    height: 150px;
    top: 50%;
    left: 10%;
    animation-delay: 10s;
  }

  .shape-4 {
    width: 250px;
    height: 250px;
    top: 20%;
    right: 10%;
    animation-delay: 15s;
  }

  @keyframes float {
    0%, 100% {
      transform: translateY(0) rotate(0deg);
    }
    25% {
      transform: translateY(-20px) rotate(90deg);
    }
    50% {
      transform: translateY(10px) rotate(180deg);
    }
    75% {
      transform: translateY(-15px) rotate(270deg);
    }
  }

  .login-container {
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 480px;
  }

  .glass-card {
    background: var(--color-sheet);
    backdrop-filter: blur(20px);
    border-radius: 24px;
    padding: 40px;
    box-shadow: 0 20px 60px var(--color-border-low);
    border: 1px solid var(--color-border-low);
    transition: all 0.3s ease;

    &:hover {
      transform: translateY(-5px);
      box-shadow: 0 25px 70px var(--color-border);
    }
  }

  .login-header {
    text-align: center;
    margin-bottom: 30px;
  }

  .logo-wrapper {
    margin-bottom: 20px;
  }

  .logo-glow {
    display: inline-block;
    padding: 15px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--color-three-container) 0%, var(--color-two-container) 100%);
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
    animation: pulse 2s infinite;
  }

  @keyframes pulse {
    0% {
      box-shadow: 0 0 0 0 rgba(102, 126, 234, 0.7);
    }
    70% {
      box-shadow: 0 0 0 20px rgba(102, 126, 234, 0);
    }
    100% {
      box-shadow: 0 0 0 0 rgba(102, 126, 234, 0);
    }
  }

  .logo {
    width: 60px;
    height: 60px;
    border-radius: 50%;
  }

  .main-title {
    margin-bottom: 8px;
    background: linear-gradient(135deg, var(--color-one) 0%, var(--color-one-container) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }


  .login-type-selector {
    margin-bottom: 30px;
  }

  .type-tabs {
    display: flex;
    background: var(--color-sheet-container);
    border-radius: 16px;
    padding: 4px;
    gap: 4px;
  }

  .type-tab {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px 8px;
    border: none;
    background: transparent;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s ease;
    font-weight: 500;

    .tab-icon {
      margin-bottom: 4px;
      font-size: 20px;
    }

    &.active {
      background: var(--color-sheet-container-lowest);
      color: var(--color-one);
    }

    &:hover:not(.active) {
      background: var(--color-sheet-container-low);
    }
  }

  .form-section {
    margin-bottom: 30px;
  }

  .login-form {
    animation: fadeIn 0.5s ease;
  }

  @keyframes fadeIn {
    from {
      opacity: 0;
      transform: translateY(10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .input-group {
    margin-bottom: 20px;
  }

  .input-wrapper {
    position: relative;
  }


  .checkbox-wrapper {
    margin-top: 16px;
  }

  .modern-checkbox {

    .link {
      color: #667eea;
      text-decoration: none;
      font-weight: 500;

      &:hover {
        text-decoration: underline;
      }
    }
  }

  .button-group {
    margin-top: 24px;
  }


  .gradient-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
  }

  .telegram-btn {
    background: linear-gradient(135deg, #0088cc 0%, #005f8a 100%) !important;
    color: white !important;
  }

  .sent-buttons {
    animation: slideDown 0.3s ease;
  }

  @keyframes slideDown {
    from {
      opacity: 0;
      max-height: 0;
    }
    to {
      opacity: 1;
      max-height: 500px;
    }
  }

  .info-card {
    display: flex;
    align-items: center;
    padding: 16px;
    border-radius: 12px;
    margin-bottom: 20px;
    background: rgba(0, 136, 204, 0.1);
    border-left: 4px solid #0088cc;
  }

  .info-icon {
    margin-right: 12px;
    color: #0088cc;
  }

  .info-text {
    font-size: 14px;
    color: #4b5563;
    line-height: 1.5;
  }

  .divider-section {
    margin: 30px 0;
  }

  .divider {
    position: relative;
    text-align: center;

    &::before {
      content: '';
      position: absolute;
      top: 50%;
      left: 0;
      right: 0;
      height: 1px;
      background: var(--color-border);
    }

    span {
      position: relative;
      padding: 0 16px;
      border:1px solid var(--color-border);
      background: var(--color-sheet);
      color: var(--color-border);
      border-radius: 30px;
      font-size: 14px;
      font-weight: 500;
    }
  }

  .social-section {
    margin-bottom: 30px;
  }


  .svg-icon-24 {
    width: 24px;
    height: 24px;
  }


  /* Responsive Design */
  @media (max-width: 640px) {
    .glass-card {
      padding: 30px 20px;
    }
  }
}
</style>