<template>
  <!-- Login page follows the approved reference design (own palette, Inter, no gold).
       Colors come from the --login-* tokens in src/index.css. -->
  <div class="login-page min-h-screen flex flex-col lg:flex-row">
    <!-- Dark brand panel -->
    <section class="login-hero relative overflow-hidden lg:w-1/2 min-h-[220px] lg:min-h-screen flex items-end lg:items-center p-8 sm:p-12 lg:p-16">
      <svg
        class="absolute inset-0 w-full h-full pointer-events-none"
        viewBox="0 0 600 800"
        preserveAspectRatio="xMidYMid slice"
        aria-hidden="true"
      >
        <defs>
          <linearGradient id="login-wave" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" class="login-wave-from" />
            <stop offset="100%" class="login-wave-to" />
          </linearGradient>
        </defs>
        <path
          v-for="(wave, i) in waves"
          :key="i"
          :d="wave.d"
          fill="none"
          stroke="url(#login-wave)"
          :stroke-width="wave.width"
          :opacity="wave.opacity"
        />
      </svg>
      <span
        v-for="(dot, i) in dots"
        :key="'dot-' + i"
        class="login-dot absolute rounded-full pointer-events-none"
        :style="{ top: dot.top, left: dot.left, width: dot.size, height: dot.size }"
        aria-hidden="true"
      ></span>

      <div class="relative z-10 max-w-md">
        <BaronLogo mode="loop" class="w-20 h-20 lg:w-28 lg:h-28 mb-5 lg:mb-8" />
        <h1 class="login-title text-3xl lg:text-4xl font-semibold leading-tight">
          {{ __('Point of Sale') }}
        </h1>
        <p class="login-text mt-3 text-sm lg:text-base leading-relaxed">
          {{ __('Fast, reliable selling, even when you are offline.') }}
        </p>
      </div>
    </section>

    <!-- Sign-in form -->
    <section class="login-form-side flex-1 flex items-center justify-center p-6 sm:p-10">
      <div class="w-full max-w-sm">
        <div class="mb-8">
          <span class="login-company-rule block w-8 h-[3px] mb-3"></span>
          <div class="login-company text-2xl font-bold tracking-tight">POS-ABS</div>
          <p class="login-subtitle mt-2 text-sm">{{ __('Access your point of sale system') }}</p>
        </div>

        <form class="space-y-5" @submit.prevent="submit">
          <div
            v-if="session.login.error"
            class="login-error-box text-sm py-2.5 px-3"
            role="alert"
          >
            <div class="font-semibold">{{ __('Login Failed') }}</div>
            <p class="mt-1 whitespace-pre-line">{{ session.login.error.messages.join('\n') }}</p>
          </div>

          <label class="block">
            <span class="login-label mb-1.5 block text-sm font-medium">{{ __('User ID / Email') }}</span>
            <input
              v-model="loginForm.email"
              required
              name="email"
              type="text"
              autocomplete="username"
              :placeholder="__('Enter your username or email')"
              :disabled="session.login.loading"
              class="login-field"
            />
          </label>

          <label class="block">
            <span class="login-label mb-1.5 block text-sm font-medium">{{ __('Password') }}</span>
            <div class="relative">
              <input
                v-model="loginForm.password"
                required
                name="password"
                :type="showPassword ? 'text' : 'password'"
                autocomplete="current-password"
                :placeholder="__('Enter your password')"
                :disabled="session.login.loading"
                class="login-field pe-10"
              />
              <button
                type="button"
                @click="showPassword = !showPassword"
                class="login-eye absolute inset-y-0 end-0 flex items-center pe-3 transition-colors focus:outline-none"
                :disabled="session.login.loading"
                tabindex="-1"
                :aria-label="showPassword ? __('Hide password') : __('Show password')"
              >
                <FeatherIcon
                  :name="showPassword ? 'eye-off' : 'eye'"
                  class="h-4 w-4"
                  :stroke-width="2"
                />
              </button>
            </div>
          </label>

          <button
            type="submit"
            class="login-button w-full text-sm font-semibold"
            :disabled="session.login.loading"
          >
            {{ session.login.loading ? __('Signing in...') : __('Sign in') }}
          </button>
        </form>

        <div class="login-divider mt-8 pt-5 text-sm">
          <a href="/login#forgot" class="login-link">{{ __('Forgot Password?') }}</a>
        </div>
      </div>
    </section>

    <!-- Shift Opening Dialog -->
    <ShiftOpeningDialog
      v-model="showShiftDialog"
      @shift-opened="handleShiftOpened"
      @dialog-closed="handleDialogClosed"
    />
  </div>
</template>

<script setup>
import { usePOSCartStore } from "@/stores/posCart"
import { usePOSUIStore } from "@/stores/posUI"
import { FeatherIcon } from "frappe-ui"
import { onMounted, reactive, ref, watch } from "vue"
import { useRouter } from "vue-router"
import BaronLogo from "../components/common/BaronLogo.vue"
import ShiftOpeningDialog from "../components/ShiftOpeningDialog.vue"
import { useShift } from "../composables/useShift"
import { session } from "../data/session"
import { ensureCSRFToken } from "../utils/csrf"
import { offlineWorker } from "../utils/offline/workerClient"

const router = useRouter()
const { shiftState } = useShift()
const cartStore = usePOSCartStore()
const uiStore = usePOSUIStore()

const loginForm = reactive({
	email: "",
	password: "",
})

const showShiftDialog = ref(false)

// Decorative wave lines and glowing dots for the dark panel
const waves = Array.from({ length: 7 }, (_, i) => {
	const y = 380 + i * 42
	return {
		d: `M -60 ${y} C 140 ${y - 110}, 360 ${y + 110}, 660 ${y - 30}`,
		width: 1 + (i % 3) * 0.4,
		opacity: 0.25 + i * 0.08,
	}
})
const dots = [
	{ top: "18%", left: "22%", size: "4px" },
	{ top: "30%", left: "70%", size: "6px" },
	{ top: "52%", left: "40%", size: "3px" },
	{ top: "64%", left: "82%", size: "5px" },
	{ top: "78%", left: "15%", size: "4px" },
	{ top: "12%", left: "88%", size: "3px" },
]
const showPassword = ref(false)

// Reset state when login page mounts
onMounted(() => {
	// Clear login form
	loginForm.email = ""
	loginForm.password = ""
	showPassword.value = false

	// Clear any login errors
	if (session.login.error) {
		session.login.reset()
	}

	// Only clear state if user is NOT logged in
	// If user is already logged in (e.g., after successful login), don't clear their session
	if (!session.isLoggedIn) {
		showShiftDialog.value = false
		cartStore.clearCart()
		uiStore.resetAllDialogs()

		// Clear any stale shift state
		shiftState.value = {
			pos_opening_shift: null,
			pos_profile: null,
			company: null,
			isOpen: false,
		}
		localStorage.removeItem("pos_shift_data")
	}
})

function submit() {
	if (!loginForm.email || !loginForm.password) {
		return
	}

	session.login.submit({
		email: loginForm.email.trim(),
		password: loginForm.password,
	})
}

// Watch for successful login
watch(
	() => session.isLoggedIn,
	async (isLoggedIn) => {
		if (isLoggedIn) {
			// Initialize CSRF token after successful login
			try {
				console.log("User logged in, initializing CSRF token...")
				await ensureCSRFToken()

				// Sync CSRF token to worker for background API calls
				if (window.csrf_token) {
					await offlineWorker.setCSRFToken(window.csrf_token)
				}
			} catch (error) {
				console.error("Failed to initialize CSRF token after login:", error)
			}

			// Show shift opening dialog after successful login
			showShiftDialog.value = true
		}
	},
)

// Watch for dialog being closed via X button (v-model update)
// When user closes dialog without action, navigate to POSSale
watch(showShiftDialog, (isOpen, wasOpen) => {
	// Only navigate if dialog was open and is now closed, and user is logged in
	if (wasOpen === true && isOpen === false && session.isLoggedIn) {
		router.push({ name: "POSSale" })
	}
})

function handleShiftOpened() {
	// Navigate to POS sale after shift is opened
	router.push({ name: "POSSale" })
}

function handleDialogClosed({ reason }) {
	// Navigate to /pos when dialog is cancelled or resumed
	// "cancelled" means user closed dialog without action
	// "resumed" means user chose to resume existing shift
	// In both cases, navigate to POSSale (existing shift will be active)
	if (reason === "cancelled" || reason === "resumed") {
		router.push({ name: "POSSale" })
	}
}

// Clear error when user starts typing
watch([() => loginForm.email, () => loginForm.password], () => {
	if (session.login.error) {
		session.login.reset()
	}
})
</script>

<style scoped>
.login-page {
	/* Inter for Latin; Arabic glyphs fall back to IBM Plex Sans Arabic */
	font-family: "SaudiRiyalSymbol", "Inter", "IBM Plex Sans Arabic", sans-serif;
}

/* Dark panel: #000110 base, navy glow in the centre fading to #01040C */
.login-hero {
	background-color: rgb(var(--login-dark));
	background-image: radial-gradient(
		ellipse at center,
		rgb(var(--login-glow)) 0%,
		rgb(var(--login-dark)) 55%,
		rgb(var(--login-edge)) 100%
	);
}
.login-wave-from {
	stop-color: rgb(var(--login-wave-from));
}
.login-wave-to {
	stop-color: rgb(var(--login-wave-to));
}
.login-dot {
	background: rgb(var(--login-dot));
	box-shadow: 0 0 10px 3px rgb(var(--login-dot) / 0.6);
}
.login-title {
	color: rgb(var(--login-title));
}
.login-text {
	color: rgb(var(--login-text));
}

/* Form side */
.login-form-side {
	background: #fff;
}
.login-company-rule {
	background: rgb(var(--login-error)); /* small red line above the company name */
}
.login-company {
	color: rgb(var(--login-company));
}
.login-subtitle {
	color: rgb(var(--login-placeholder));
}
.login-label {
	color: rgb(var(--login-field-text));
}

.login-field {
	display: block;
	width: 100%;
	height: var(--login-field-height);
	padding: 0 0.75rem;
	background: #fff;
	color: rgb(var(--login-field-text));
	border: 1px solid rgb(var(--login-field-border));
	border-radius: var(--login-radius);
	font-size: 0.875rem;
	transition: border-color 0.15s ease;
}
.login-field.pe-10 {
	padding-inline-end: 2.5rem;
}
.login-field::placeholder {
	color: rgb(var(--login-placeholder));
	opacity: 1;
}
.login-field:hover,
.login-field:focus {
	border-color: rgb(var(--login-field-border-hover));
	outline: none;
	box-shadow: none; /* cancel @tailwindcss/forms focus ring */
}
.login-field:disabled {
	opacity: 0.6;
}

.login-eye {
	color: rgb(var(--login-placeholder));
}
.login-eye:hover {
	color: rgb(var(--login-field-text));
}

.login-button {
	height: var(--login-field-height);
	border-radius: var(--login-radius);
	background: rgb(var(--login-btn));
	color: #fff;
	transition: background-color 0.15s ease;
}
.login-button:hover:not(:disabled) {
	background: rgb(var(--login-btn-hover));
}
.login-button:active:not(:disabled) {
	background: rgb(var(--login-btn-active));
}
.login-button:disabled {
	opacity: 0.6;
	cursor: not-allowed;
}

.login-error-box {
	color: rgb(var(--login-error));
	background: rgb(var(--login-error) / 0.06);
	border-inline-start: 3px solid rgb(var(--login-error));
	border-radius: var(--login-radius);
}

.login-divider {
	border-top: 1px solid rgb(var(--login-divider));
}
.login-link {
	color: rgb(var(--login-link));
}
.login-link:hover {
	text-decoration: underline;
}
</style>
