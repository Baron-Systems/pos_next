<template>
	<!-- Connection status: always visible at the bottom of the sidebar.
	     Click syncs pending offline invoices (same action as the old header icon). -->
	<button
		type="button"
		@click="emit('sync-click')"
		:class="[
			'relative w-12 h-12 rounded-control flex items-center justify-center transition-colors group',
			isOffline
				? 'bg-warning/20 text-warning hover:bg-warning/30'
				: 'text-success hover:bg-white/10',
			isSyncing ? 'animate-pulse' : '',
		]"
		:title="isOffline ? __('Offline ({0} pending)', [pendingInvoicesCount]) : __('Online - Click to sync')"
		:aria-label="isOffline ? __('Offline mode active') : __('Online mode active')"
	>
		<svg v-if="!isOffline" class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true">
			<path d="M1 9l2 2c4.97-4.97 13.03-4.97 18 0l2-2C16.93 2.93 7.08 2.93 1 9zm8 8l3 3 3-3c-1.65-1.66-4.34-1.66-6 0zm-4-4l2 2c2.76-2.76 7.24-2.76 10 0l2-2C15.14 9.14 8.87 9.14 5 13z" />
		</svg>
		<svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
			<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18.364 5.636a9 9 0 010 12.728m0 0l-2.829-2.829m2.829 2.829L21 21M15.536 8.464a5 5 0 010 7.072m0 0l-2.829-2.829m-4.243 2.829a4.978 4.978 0 01-1.414-2.83m-1.414 5.658a9 9 0 01-2.167-9.238m7.824 2.167a1 1 0 111.414 1.414m-1.414-1.414L3 3m8.293 8.293l1.414 1.414" />
		</svg>
		<span
			v-if="pendingInvoicesCount > 0"
			class="absolute -top-1 -end-1 bg-warning text-white text-[10px] font-bold rounded-full min-w-[20px] h-5 px-1 flex items-center justify-center ring-2 ring-pos-sidebar"
		>
			{{ pendingInvoicesCount }}
		</span>
	</button>
</template>

<script setup>
defineProps({
	isOffline: { type: Boolean, default: false },
	isSyncing: { type: Boolean, default: false },
	pendingInvoicesCount: { type: Number, default: 0 },
})
const emit = defineEmits(["sync-click"])
</script>
