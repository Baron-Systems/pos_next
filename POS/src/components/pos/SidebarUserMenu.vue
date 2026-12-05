<template>
	<!-- User button at the bottom of the sidebar; opens a side panel that holds
	     everything the old top bar had (time, shift, tools, language, theme, logout). -->
	<button
		ref="triggerRef"
		type="button"
		@click="toggle"
		:class="[
			'w-12 h-12 rounded-control flex items-center justify-center transition-colors',
			isOpen ? 'bg-white/15' : 'hover:bg-white/10',
		]"
		:title="userName"
		:aria-label="__('User menu')"
		:aria-expanded="isOpen"
		aria-haspopup="menu"
	>
		<span
			class="w-9 h-9 rounded-full overflow-hidden flex items-center justify-center bg-gold text-gold-fg text-sm font-bold ring-2"
			:class="isOpen ? 'ring-gold' : 'ring-white/20'"
		>
			<img v-if="userImage" :src="userImage" :alt="userName" class="w-full h-full object-cover" />
			<span v-else>{{ initials }}</span>
		</span>
	</button>

	<Teleport to="body">
		<Transition
			enter-active-class="transition duration-100 ease-out"
			enter-from-class="opacity-0 scale-95"
			leave-active-class="transition duration-75 ease-in"
			leave-to-class="opacity-0 scale-95"
		>
			<div
				v-if="isOpen"
				ref="panelRef"
				role="menu"
				tabindex="-1"
				class="fixed z-[300] outline-none w-72 max-h-[calc(100vh-16px)] overflow-y-auto bg-pos-card border border-pos-line rounded-card shadow-2xl text-start"
				:style="panelStyle"
				@click="onPanelClick"
			>
				<!-- Who / where -->
				<div class="px-4 pt-4 pb-3 border-b border-pos-line">
					<div class="flex items-center gap-3">
						<span class="w-10 h-10 rounded-full overflow-hidden flex items-center justify-center bg-brand text-brand-fg text-sm font-bold flex-shrink-0">
							<img v-if="userImage" :src="userImage" :alt="userName" class="w-full h-full object-cover" />
							<span v-else>{{ initials }}</span>
						</span>
						<div class="min-w-0 flex-1">
							<p class="text-sm font-bold text-pos-fg truncate">{{ userName }}</p>
							<p v-if="profileName" class="text-xs text-pos-muted truncate">{{ profileName }}</p>
						</div>
						<span class="text-[10px] font-semibold bg-brand-soft text-brand-link rounded-md px-1.5 py-0.5 flex-shrink-0">v{{ appVersion }}</span>
					</div>
					<div class="mt-3 grid grid-cols-2 gap-2">
						<div class="rounded-control bg-pos-bg px-2.5 py-1.5">
							<p class="text-[10px] text-pos-muted">{{ __('Time') }}</p>
							<p class="text-sm font-bold text-pos-fg tabular-nums" dir="ltr">{{ currentTime }}</p>
						</div>
						<div v-if="shiftDuration" class="rounded-control bg-success-soft px-2.5 py-1.5">
							<p class="text-[10px] text-success">{{ __('Shift Open:') }}</p>
							<p class="text-sm font-bold text-success tabular-nums truncate">{{ shiftDuration }}</p>
						</div>
					</div>
				</div>

				<!-- Quick tools (former header icons) -->
				<div class="px-3 py-3 border-b border-pos-line grid grid-cols-4 gap-1.5" data-keep-open>
					<button type="button" class="tool" :title="isRefreshing ? __('Refreshing...') : __('Refresh Items')" @click="emit('refresh-click')">
						<FeatherIcon name="refresh-cw" class="w-5 h-5" :class="isRefreshing ? 'animate-spin' : ''" />
						<span>{{ __('Refresh') }}</span>
					</button>
					<button type="button" class="tool" :title="__('Print Invoice')" @click="emit('printer-click'); close()">
						<FeatherIcon name="printer" class="w-5 h-5" />
						<span>{{ __('Print') }}</span>
					</button>
					<button
						type="button"
						class="tool"
						:class="showSuccessDialog ? 'tool--on' : ''"
						role="switch"
						:aria-checked="showSuccessDialog"
						:title="showSuccessDialog ? __('Show success dialog after invoice') : __('Hide success dialog after invoice')"
						@click="emit('toggle-success-dialog')"
					>
						<FeatherIcon name="check-circle" class="w-5 h-5" />
						<span>{{ __('Success') }}</span>
					</button>
					<button
						type="button"
						class="tool"
						:class="showCache ? 'tool--on' : ''"
						:aria-expanded="showCache"
						:title="cacheAriaLabel"
						@click="showCache = !showCache"
					>
						<span class="relative">
							<FeatherIcon name="database" class="w-5 h-5" />
							<span class="absolute -top-0.5 -end-0.5 w-2 h-2 rounded-full ring-2 ring-pos-card" :class="cacheDotClass"></span>
						</span>
						<span>{{ __('Cache') }}</span>
					</button>
				</div>

				<!-- Cache details (expands from the Cache tool) -->
				<div v-if="showCache" class="mx-3 my-3 rounded-control border border-pos-line bg-pos-bg p-3 text-xs" data-keep-open>
					<div class="flex items-center justify-between mb-2">
						<span class="font-semibold text-pos-fg">{{ __('Cache') }}</span>
						<span class="px-2 py-0.5 rounded-full text-[10px] font-bold" :class="cacheBadgeClass">{{ cacheStatus }}</span>
					</div>
					<div class="flex justify-between py-0.5"><span class="text-pos-muted">{{ __('Items:') }}</span><span class="font-semibold text-pos-fg">{{ cacheStats?.items || 0 }}</span></div>
					<div v-if="cacheStats?.lastSync" class="flex justify-between py-0.5"><span class="text-pos-muted">{{ __('Last Sync:') }}</span><span class="font-semibold text-pos-fg" dir="ltr">{{ lastSync }}</span></div>
					<div v-if="stockSyncActive" class="flex justify-between py-0.5"><span class="text-pos-muted">{{ __('Auto-Sync:') }}</span><span class="font-semibold text-success">{{ __('Active') }}</span></div>
					<button
						type="button"
						class="mt-2 w-full h-8 rounded-control font-semibold transition-colors"
						:class="isOffline ? 'bg-pos-line text-pos-muted cursor-not-allowed' : 'bg-danger-soft text-danger hover:bg-danger hover:text-white'"
						:disabled="isOffline"
						:title="isOffline ? __('Cannot clear cache while offline') : __('Clear all cached data')"
						@click="emit('clear-cache'); close()"
					>
						{{ __('Clear Cache') }}
					</button>
				</div>

				<!-- Page actions passed in by POSSale (view shift, drafts, history…) -->
				<div v-if="$slots['menu-items']" class="py-1">
					<slot name="menu-items"></slot>
				</div>
				<div v-if="$slots['additional-actions']" class="py-1 border-t border-pos-line">
					<slot name="additional-actions"></slot>
				</div>

				<!-- Preferences -->
				<div class="py-1 border-t border-pos-line" data-keep-open>
					<button
						type="button"
						role="switch"
						:aria-checked="isDark"
						@click="toggleTheme"
						class="w-full text-start px-4 py-2.5 text-sm text-pos-fg hover:bg-pos-bg flex items-center gap-3 transition-colors"
					>
						<FeatherIcon :name="isDark ? 'moon' : 'sun'" class="w-5 h-5 text-pos-muted" />
						<span class="flex-1">{{ __('Baron Night') }}</span>
						<span class="relative inline-flex w-9 h-5 rounded-full transition-colors flex-shrink-0" :class="isDark ? 'bg-brand' : 'bg-pos-line'">
							<span class="absolute top-0.5 start-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform" :class="isDark ? 'translate-x-4 rtl:-translate-x-4' : ''"></span>
						</span>
					</button>
					<button
						type="button"
						role="switch"
						:aria-checked="uiStore.swapPanels"
						@click="uiStore.toggleSwapPanels()"
						class="hidden lg:flex w-full text-start px-4 py-2.5 text-sm text-pos-fg hover:bg-pos-bg items-center gap-3 transition-colors"
					>
						<FeatherIcon name="repeat" class="w-5 h-5 text-pos-muted" />
						<span class="flex-1">{{ __('Swap cart side') }}</span>
						<span class="relative inline-flex w-9 h-5 rounded-full transition-colors flex-shrink-0" :class="uiStore.swapPanels ? 'bg-brand' : 'bg-pos-line'">
							<span class="absolute top-0.5 start-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform" :class="uiStore.swapPanels ? 'translate-x-4 rtl:-translate-x-4' : ''"></span>
						</span>
					</button>
					<button
						type="button"
						@click="showLanguages = !showLanguages"
						class="w-full text-start px-4 py-2.5 text-sm text-pos-fg hover:bg-pos-bg flex items-center gap-3 transition-colors"
						:aria-expanded="showLanguages"
					>
						<FeatherIcon name="globe" class="w-5 h-5 text-pos-muted" />
						<span class="flex-1">{{ __('Language') }}</span>
						<img :src="supportedLocales[locale]?.flagUrlSvg" :alt="supportedLocales[locale]?.name" class="w-5 h-3.5 object-cover rounded-sm shadow-sm" />
						<FeatherIcon name="chevron-down" class="w-4 h-4 text-pos-muted transition-transform" :class="showLanguages ? 'rotate-180' : ''" />
					</button>
					<div v-if="showLanguages" class="bg-pos-bg border-y border-pos-line">
						<button
							v-for="(config, code) in supportedLocales"
							:key="code"
							type="button"
							@click="changeLanguage(code)"
							class="w-full text-start ps-12 pe-4 py-2 text-sm flex items-center gap-3 transition-colors"
							:class="locale === code ? 'bg-brand-soft text-brand-link font-semibold' : 'text-pos-fg hover:bg-pos-line/60'"
						>
							<img :src="config.flagUrlSvg" :alt="config.name" class="w-5 h-3.5 object-cover rounded-sm shadow-sm" />
							<span class="flex-1">{{ config.nativeName }}</span>
							<FeatherIcon v-if="locale === code" name="check" class="w-4 h-4" />
						</button>
					</div>
				</div>

				<!-- Logout -->
				<div class="py-1 border-t border-pos-line">
					<button
						type="button"
						@click="emit('logout'); close()"
						class="w-full text-start px-4 py-2.5 text-sm text-danger hover:bg-danger-soft flex items-center gap-3 transition-colors"
					>
						<FeatherIcon name="log-out" class="w-5 h-5" />
						<span>{{ __('Logout') }}</span>
					</button>
				</div>
			</div>
		</Transition>
	</Teleport>
</template>

<script setup>
import { useLocale } from "@/composables/useLocale"
import { useTheme } from "@/composables/useTheme"
import { usePOSUIStore } from "@/stores/posUI"
import { FeatherIcon } from "frappe-ui"
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue"
import { version } from "../../../package.json"

const props = defineProps({
	userName: { type: String, required: true },
	userImage: { type: String, default: null },
	profileName: { type: String, default: null },
	currentTime: { type: String, default: "" },
	shiftDuration: { type: String, default: null },
	isOffline: { type: Boolean, default: false },
	cacheSyncing: { type: Boolean, default: false },
	cacheStats: { type: Object, default: () => ({ items: 0, lastSync: null }) },
	stockSyncActive: { type: Boolean, default: false },
	isRefreshing: { type: Boolean, default: false },
	showSuccessDialog: { type: Boolean, default: true },
})
const emit = defineEmits([
	"refresh-click",
	"printer-click",
	"toggle-success-dialog",
	"clear-cache",
	"logout",
	"menu-opened",
	"menu-closed",
])

const appVersion = version
const { locale, supportedLocales, changeLocale } = useLocale()
const { isDark, toggleTheme } = useTheme()
const uiStore = usePOSUIStore()

const triggerRef = ref(null)
const panelRef = ref(null)
const isOpen = ref(false)
const showCache = ref(false)
const showLanguages = ref(false)
const panelStyle = ref({})

const initials = computed(() => {
	const parts = String(props.userName || "").trim().split(/\s+/).filter(Boolean)
	if (parts.length === 0) return "?"
	if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
	return parts[0].substring(0, 2).toUpperCase()
})

// Panel opens beside the sidebar, bottom-aligned with the button.
// Sidebar sits at the inline start, so the panel goes toward the content.
function place() {
	const btn = triggerRef.value
	if (!btn) return
	const r = btn.getBoundingClientRect()
	const rtl = document.documentElement.getAttribute("dir") === "rtl"
	const gap = 10
	const style = { bottom: `${Math.max(8, window.innerHeight - r.bottom)}px` }
	if (rtl) style.right = `${window.innerWidth - r.left + gap}px`
	else style.left = `${r.right + gap}px`
	panelStyle.value = style
}

function open() {
	place()
	isOpen.value = true
}
function close() {
	isOpen.value = false
}
function toggle() {
	isOpen.value ? close() : open()
}

// Slot items (page actions) close the panel; tools/preferences keep it open.
function onPanelClick(event) {
	if (event.target.closest("[data-keep-open]")) return
	if (event.target.closest("button, a")) close()
}

async function changeLanguage(code) {
	if (code === locale.value) return
	close()
	await changeLocale(code)
}

function onDocClick(event) {
	if (!isOpen.value) return
	if (triggerRef.value?.contains(event.target) || panelRef.value?.contains(event.target)) return
	close()
}
function onKey(event) {
	if (event.key === "Escape") close()
}

watch(isOpen, async (value) => {
	if (value) {
		emit("menu-opened")
		document.addEventListener("click", onDocClick, true)
		document.addEventListener("keydown", onKey)
		window.addEventListener("resize", place)
		await nextTick()
		panelRef.value?.focus?.()
	} else {
		emit("menu-closed")
		showCache.value = false
		showLanguages.value = false
		document.removeEventListener("click", onDocClick, true)
		document.removeEventListener("keydown", onKey)
		window.removeEventListener("resize", place)
	}
})
onBeforeUnmount(() => {
	document.removeEventListener("click", onDocClick, true)
	document.removeEventListener("keydown", onKey)
	window.removeEventListener("resize", place)
})

// Cache helpers (moved from the old header)
const cacheEmpty = computed(() => !props.cacheStats || props.cacheStats.items === 0)
const cacheStatus = computed(() =>
	cacheEmpty.value ? __("Empty") : props.cacheSyncing ? __("Syncing") : __("Ready"),
)
const cacheAriaLabel = computed(() =>
	cacheEmpty.value ? __("Cache empty") : props.cacheSyncing ? __("Cache syncing") : __("Cache ready"),
)
const cacheDotClass = computed(() =>
	cacheEmpty.value ? "bg-danger" : props.cacheSyncing ? "bg-warning animate-pulse" : "bg-success",
)
const cacheBadgeClass = computed(() =>
	cacheEmpty.value
		? "bg-danger-soft text-danger"
		: props.cacheSyncing
			? "bg-warning-soft text-warning"
			: "bg-success-soft text-success",
)
const lastSync = computed(() => {
	if (!props.cacheStats?.lastSync) return __("Never")
	return new Date(props.cacheStats.lastSync).toLocaleTimeString("en-US", {
		hour: "2-digit",
		minute: "2-digit",
		second: "2-digit",
	})
})
</script>

<style scoped>
.tool {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 0.25rem;
	padding: 0.5rem 0.25rem;
	border-radius: var(--pos-radius-control);
	font-size: 10px;
	font-weight: 600;
	color: rgb(var(--pos-muted));
	transition: background-color 0.15s, color 0.15s;
}
.tool:hover {
	background: rgb(var(--pos-bg));
	color: rgb(var(--brand-link));
}
.tool--on {
	background: rgb(var(--brand-soft));
	color: rgb(var(--brand-link));
}
</style>
