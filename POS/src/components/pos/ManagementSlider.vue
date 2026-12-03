<template>
	<!-- Mobile drawer backdrop -->
	<div
		v-if="mobileOpen"
		class="lg:hidden absolute inset-0 bg-black/30 z-[140]"
		@click="emit('close')"
	></div>

	<!-- Icon-Only Sidebar - Always visible on desktop, drawer on mobile (toggled from the tab bar).
	     Replaces the old top bar: logo on top, page buttons in the middle,
	     connection status + user menu at the bottom (#footer slot). -->
	<div
		:class="[
			'w-16 flex-shrink-0 bg-pos-sidebar border-e border-white/10 flex-col items-stretch lg:flex lg:static lg:shadow-none lg:overflow-visible',
			mobileOpen ? 'flex absolute inset-y-0 start-0 z-[150] shadow-xl overflow-y-auto' : 'hidden'
		]"
	>
		<!-- Logo (draws in once) with the gold logo rule -->
		<div class="relative h-16 flex-shrink-0 flex items-center justify-center after:absolute after:bottom-0 after:inset-x-3 after:h-[2px] after:rounded-full after:bg-gold">
			<BaronLogo mode="once" class="w-9 h-9" />
		</div>

		<!-- Page buttons; scroll only on short screens so tooltips are not clipped on tall ones -->
		<nav class="flex-1 min-h-0 flex flex-col items-center gap-2 py-3 [@media(max-height:780px)]:overflow-y-auto [@media(max-height:780px)]:overflow-x-hidden">
		<!-- Promotions -->
		<button
			@click="handleMenuClick('promotions')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'promotions'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('Promotions')"
		>
			<FeatherIcon name="tag" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('Promotions') }}
			</div>
		</button>

		<!-- Products -->
		<button
			v-if="settingsStore.allowStockLookup"
			@click="handleMenuClick('products')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'products'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('Products')"
		>
			<FeatherIcon name="package" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('Products') }}
			</div>
		</button>

		<!-- Reports -->
		<button
			@click="handleMenuClick('reports')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'reports'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('Reports')"
		>
			<FeatherIcon name="bar-chart-2" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('Reports') }}
			</div>
		</button>

		<!-- Invoices -->
		<button
			@click="handleMenuClick('invoices')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'invoices'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('Invoice Management')"
		>
			<FeatherIcon name="file-text" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('Invoice Management') }}
			</div>
		</button>

		<!-- Sales Orders -->
		<button
			@click="handleMenuClick('sales-orders')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'sales-orders'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('طلبات المبيعات')"
		>
			<FeatherIcon name="clipboard" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('طلبات المبيعات') }}
			</div>
		</button>

		<!-- Shift Notes -->
		<button
			@click="handleMenuClick('shift-notes')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'shift-notes'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('ملاحظات الوردية')"
		>
			<FeatherIcon name="message-square" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('ملاحظات الوردية') }}
			</div>
		</button>

		<!-- Currency Exchange -->
		<button
			v-if="showCurrencyExchange"
			@click="handleMenuClick('currency-exchange')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'currency-exchange'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('Currency Exchange')"
		>
			<FeatherIcon name="dollar-sign" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('Currency Exchange') }}
			</div>
		</button>

		<!-- Cash to Card Transfer -->
		<button
			v-if="hasMultiplePaymentMethods"
			@click="handleMenuClick('cash-to-card')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'cash-to-card'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('تحويل نقدي إلى بطاقة')"
		>
			<FeatherIcon name="repeat" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('تحويل نقدي إلى بطاقة') }}
			</div>
		</button>

		<!-- Expenses -->
		<button
			v-if="settingsStore.allowShiftExpense"
			@click="handleMenuClick('expenses')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'expenses'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('مصاريف الوردية')"
		>
			<FeatherIcon name="file-minus" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('مصاريف الوردية') }}
			</div>
		</button>

		<!-- Cart Only -->
		<button
			@click="emit('toggle-cart-only')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				cartOnly
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('وضع السلة')"
		>
			<FeatherIcon name="columns" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('وضع السلة') }}
			</div>
		</button>

		<!-- Divider -->
		<div class="w-8 border-t border-white/15 my-2"></div>

		<!-- Supplier -->
		<button
			v-if="settingsStore.allowSupplierPayment"
			@click="handleMenuClick('supplier')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'supplier'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('المورد')"
		>
			<FeatherIcon name="truck" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('المورد') }}
			</div>
		</button>

		<!-- Settings -->
		<button
			@click="handleMenuClick('settings')"
			:class="[
				'w-12 h-12 rounded-control flex items-center justify-center transition-all relative group',
				activeMenu === 'settings'
					? 'bg-white/10 text-gold before:absolute before:inset-y-2 before:-start-2 before:w-[3px] before:rounded-full before:bg-gold'
					: 'text-pos-sidebar-fg/70 hover:bg-white/10 hover:text-pos-sidebar-fg'
			]"
			:title="__('Settings')"
		>
			<FeatherIcon name="settings" class="w-5 h-5" />
			<div class="absolute start-full ms-2 px-2 py-1 bg-pos-fg text-pos-card text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
				{{ __('Settings') }}
			</div>
		</button>
		</nav>

		<!-- Always-visible footer: connection status + user menu -->
		<div v-if="$slots.footer" class="flex-shrink-0 flex flex-col items-center gap-1.5 py-2 border-t border-white/10">
			<slot name="footer"></slot>
		</div>
	</div>
</template>

<script setup>
import BaronLogo from "@/components/common/BaronLogo.vue"
import { usePOSSettingsStore } from "@/stores/posSettings"
import { FeatherIcon } from "frappe-ui"
import { ref } from "vue"

const settingsStore = usePOSSettingsStore()
const props = defineProps({
	showCurrencyExchange: { type: Boolean, default: false },
	hasMultiplePaymentMethods: { type: Boolean, default: false },
	cartOnly: { type: Boolean, default: false },
	mobileOpen: { type: Boolean, default: false },
})
const emit = defineEmits(["menu-clicked", "toggle-cart-only", "close"])

const activeMenu = ref("")

function handleMenuClick(menuItem) {
	activeMenu.value = menuItem
	emit("menu-clicked", menuItem)
}
</script>
