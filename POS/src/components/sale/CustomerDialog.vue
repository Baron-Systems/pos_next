<template>
	<Dialog v-model="show" :options="{ title: __('Select Customer'), size: 'lg' }">
		<template #body-title>
			<h3>{{ __('Select Customer') }}</h3>
			<span class="sr-only">{{ __('Search and select a customer for the transaction') }}</span>
		</template>
		<template #body-content>
			<div class="flex flex-col gap-4">
				<!-- Search Input -->
				<div class="relative">
					<!-- Search Icon -->
					<div class="absolute inset-y-0 start-0 ps-3 flex items-center pointer-events-none">
						<svg
							class="h-5 w-5 text-pos-muted/70"
							fill="none"
							stroke="currentColor"
							viewBox="0 0 24 24"
						>
							<path
								stroke-linecap="round"
								stroke-linejoin="round"
								stroke-width="2"
								d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
							/>
						</svg>
					</div>
					<!-- Search Input -->
					<input
						id="customer-search"
						name="customer-search"
						:value="searchTerm"
						@input="handleSearchInput"
						type="text"
						:placeholder="__('Search customers by name, mobile, or email...')"
						class="w-full h-11 text-sm border border-pos-line rounded-lg ps-10 pe-9 bg-pos-bg focus:bg-pos-card focus:outline-none focus:ring-2 focus:ring-brand focus:border-transparent transition-colors"
						@keydown="handleKeydown"
						autofocus
						autocomplete="off"
						:aria-label="__('Search customers')"
					/>
					<!-- Clear Button -->
					<button v-if="searchTerm" @click="customerStore.clearSearch()" class="absolute inset-y-0 end-0 pe-3 text-pos-muted/70 hover:text-pos-muted">
						<svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
						</svg>
					</button>
				</div>
				<p v-if="!loading && allCustomers.length > 0" class="text-start text-xs text-pos-muted mt-0">
					<span v-if="showingRecent" class="text-brand-link font-medium">⭐ {{ __('All Customers ({0})', [allCustomers.length]) }}</span>
					<span v-else>{{ __('{0} of {1} customers', [customers.length, allCustomers.length]) }}</span>
					<span v-if="customers.length > 0" class="text-pos-muted/70 ms-1">{{ __('• Use ↑↓ to navigate, Enter to select') }}</span>
				</p>

				<!-- Smart Recommendations -->
				<div v-if="recommendations.length > 0" class="flex flex-wrap gap-2 -mt-2">
					<div
						v-for="rec in recommendations"
						:key="rec.type"
						class="inline-flex items-center gap-1 px-2 py-1 bg-brand-soft text-brand-link rounded-md text-xs"
					>
						<span>{{ rec.icon }}</span>
						<span>{{ rec.text }}</span>
					</div>
				</div>

				<!-- Customers List - Optimized rendering -->
				<div ref="customerListRef" class="max-h-[70vh] overflow-y-auto" style="will-change: scroll-position;">
					<div v-if="loading" class="text-center py-8">
						<div
							class="animate-spin rounded-full h-8 w-8 border-b-2 border-brand mx-auto"
						></div>
						<p class="mt-2 text-sm text-pos-muted">{{ __('Loading customers...') }}</p>
					</div>

					<div
						v-else-if="allCustomers.length === 0 && !loading"
						class="text-center py-8"
					>
						<svg
							class="mx-auto h-12 w-12 text-pos-muted/70"
							fill="none"
							stroke="currentColor"
							viewBox="0 0 24 24"
						>
							<path
								stroke-linecap="round"
								stroke-linejoin="round"
								stroke-width="2"
								d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z"
							/>
						</svg>
						<p class="mt-2 text-sm text-pos-muted">{{ __('No customers available') }}</p>
						<p class="text-xs text-pos-muted/70 mt-1">
							{{ __('Create your first customer to get started') }}
						</p>
					</div>

					<div
						v-else-if="customers.length === 0 && searchTerm.trim().length > 0"
						class="text-center py-8"
					>
						<svg
							class="mx-auto h-12 w-12 text-pos-muted/70"
							fill="none"
							stroke="currentColor"
							viewBox="0 0 24 24"
						>
							<path
								stroke-linecap="round"
								stroke-linejoin="round"
								stroke-width="2"
								d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
							/>
						</svg>
						<p class="mt-2 text-sm font-medium text-pos-fg">{{ __('No results for "{0}"', [searchTerm]) }}</p>
						<p class="text-xs text-pos-muted mt-1">
							{{ __('Try a different search term or create a new customer') }}
						</p>
					</div>

					<!-- Optimized list rendering with v-memo for performance -->
					<div v-else class="flex flex-col gap-2">
						<button
							v-for="(customer, index) in customers"
							:key="customer.name"
							v-memo="[customer.name, customer.is_frozen, index === selectedIndex]"
							:ref="(el) => setCustomerItemRef(el, customer.name)"
							@click="selectCustomer(customer)"
							:class="[
								'w-full text-start p-3 rounded-lg border transition-all duration-75',
								index === selectedIndex
									? 'border-gold bg-gold-soft ring-1 ring-gold shadow-md'
									: 'bg-pos-card border-pos-line hover:border-brand/50 hover:bg-brand-soft'
							]"
						>
							<div class="flex items-start justify-between gap-3">
								<div
									class="w-10 h-10 rounded-full bg-brand text-brand-fg flex items-center justify-center text-base font-bold flex-shrink-0"
									aria-hidden="true"
								>{{ (customer.customer_name || customer.name || '?').trim().charAt(0) }}</div>
								<div class="flex-1 min-w-0">
									<div class="font-semibold text-sm text-pos-fg truncate">
										{{ customer.customer_name }}<span v-if="Number(customer.is_frozen)" class="ms-1 inline-block px-1.5 py-0.5 rounded bg-warning-soft text-warning text-[9px] font-bold align-middle">{{ __('مجمّد') }}</span>
									</div>
									<div class="text-xs text-pos-muted mt-1 flex flex-wrap gap-x-3 gap-y-0.5" dir="auto">
										<span v-if="customer.mobile_no">📱 {{ customer.mobile_no }}</span>
										<span v-if="customer.email_id">✉️ {{ customer.email_id }}</span>
									</div>
									<div v-if="customer.customer_group" class="text-xs text-pos-muted mt-1">
										{{ customer.customer_group }}
									</div>
								</div>
								<div class="ms-2 flex-shrink-0 flex items-center gap-2">
									<!-- Favorite Heart Button -->
									<button
										type="button"
										@click.stop="toggleFavoriteCustomer(customer.name)"
										:class="[
											'w-8 h-8 rounded-full flex items-center justify-center transition-all duration-150',
											isFavoriteCustomer(customer.name)
												? 'bg-gold text-gold-fg hover:bg-gold/90'
												: 'bg-pos-bg text-pos-muted/70 hover:bg-pos-line hover:text-pos-muted'
										]"
										:title="isFavoriteCustomer(customer.name) ? __('Remove from favorites') : __('Set as favorite customer')"
									>
										<svg
											class="w-5 h-5"
											:fill="isFavoriteCustomer(customer.name) ? 'currentColor' : 'none'"
											stroke="currentColor"
											viewBox="0 0 24 24"
										>
											<path
												stroke-linecap="round"
												stroke-linejoin="round"
												stroke-width="2"
												d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
											/>
										</svg>
									</button>
									<div v-if="index === selectedIndex">
										<svg class="h-5 w-5 text-gold-fg" fill="currentColor" viewBox="0 0 20 20">
											<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
										</svg>
									</div>
								</div>
							</div>
						</button>
					</div>
				</div>

				<!-- Create New Customer Link -->
				<div v-if="settingsStore.allowCreateCustomer" class="pt-4 border-t border-pos-line">
					<button
						@click="createNewCustomer"
						class="w-full h-11 px-4 text-sm font-semibold text-brand-link border border-dashed border-brand/40 hover:border-brand hover:bg-brand-soft rounded-lg transition-colors"
					>
						{{ __('+ Create New Customer') }}
					</button>
				</div>
			</div>
		</template>

		<template #actions>
			<Button variant="subtle" @click="show = false">{{ __('Cancel') }}</Button>
		</template>
	</Dialog>

	<!-- Create Customer Dialog -->
	<CreateCustomerDialog
		v-model="showCreateDialog"
		:pos-profile="posProfile"
		@customer-created="handleCustomerCreated"
	/>
</template>

<script setup>
import { useCustomerSearchStore } from "@/stores/customerSearch"
import { usePOSSettingsStore } from "@/stores/posSettings"
import { useToast } from "@/composables/useToast"
import { Button, Dialog } from "frappe-ui"
import { storeToRefs } from "pinia"
import { computed, nextTick, onMounted, ref, watch } from "vue"
import CreateCustomerDialog from "./CreateCustomerDialog.vue"

const props = defineProps({
	modelValue: Boolean,
	posProfile: String,
})

const emit = defineEmits(["update:modelValue", "customer-selected"])

// Use Pinia store
const customerStore = useCustomerSearchStore()
const settingsStore = usePOSSettingsStore()
const {
	filteredCustomers,
	loading,
	selectedIndex,
	searchTerm,
	allCustomers,
	recommendations,
} = storeToRefs(customerStore)

// Favorite customer helpers
const { toggleFavoriteCustomer, isFavoriteCustomer } = customerStore

// Local state
const showCreateDialog = ref(false)
const customerItemRefs = ref(new Map())
const customerListRef = ref(null)

function setCustomerItemRef(el, customerName) {
	if (el) customerItemRefs.value.set(customerName, el)
	else customerItemRefs.value.delete(customerName)
}

const show = computed({
	get: () => props.modelValue,
	set: (val) => emit("update:modelValue", val),
})

// Alias for template compatibility
const customers = computed(() => filteredCustomers.value)

// Show recent customers label
const showingRecent = computed(
	() => !searchTerm.value && customers.value.length > 0,
)

// Load customers when dialog opens
watch(show, (newVal) => {
	if (newVal) {
		customerStore.clearSearch()
		// loadAllCustomers will skip if already loaded (unless forceReload=true)
		customerStore.loadAllCustomers(props.posProfile)
	}
})

// Handle search input with instant reactivity
function handleSearchInput(event) {
	const value = event.target.value
	customerStore.setSearchTerm(value)
}

// Keyboard navigation
function handleKeydown(event) {
	if (customers.value.length === 0) return

	if (event.key === "ArrowDown") {
		event.preventDefault()
		customerStore.setSelectedIndex(
			Math.min(selectedIndex.value + 1, customers.value.length - 1),
		)
	} else if (event.key === "ArrowUp") {
		event.preventDefault()
		customerStore.setSelectedIndex(Math.max(selectedIndex.value - 1, -1))
	} else if (event.key === "Enter") {
		event.preventDefault()
		if (
			selectedIndex.value >= 0 &&
			selectedIndex.value < customers.value.length
		) {
			selectCustomer(customers.value[selectedIndex.value])
		} else if (customers.value.length === 1) {
			selectCustomer(customers.value[0])
		}
	} else if (event.key === "Escape") {
		show.value = false
	}
}

onMounted(() => {
	if (props.posProfile) {
		customerStore.loadAllCustomers(props.posProfile)
		customerStore.loadCustomerHistory()
	}
})

// Keep the keyboard-focused customer visible in the list
watch(selectedIndex, (newIndex) => {
	if (newIndex < 0) return

	const customer = customers.value[newIndex]
	if (!customer) return

	nextTick(() => {
		const el = customerItemRefs.value.get(customer.name)
		if (el && customerListRef.value) {
			el.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
		}
	})
})

function selectCustomer(customer) {
	// Frozen customers stay visible but cannot be transacted
	if (customer && Number(customer.is_frozen)) {
		useToast().showError(__("{0} is frozen. Please contact the manager.", [customer.customer_name || customer.name]))
		return
	}
	// Track selection for recommendations
	customerStore.trackCustomerSelection(customer.name)

	emit("customer-selected", customer)
	show.value = false
}

function createNewCustomer() {
	if (!settingsStore.allowCreateCustomer) return
	showCreateDialog.value = true
}

async function handleCustomerCreated(customer) {
	if (props.posProfile) {
		await customerStore.addCustomerToCache(customer)
	}

	// Track new customer selection
	customerStore.trackCustomerSelection(customer.name)

	emit("customer-selected", customer)
	show.value = false
}
</script>

<style scoped>
.sr-only {
	position: absolute;
	width: 1px;
	height: 1px;
	padding: 0;
	margin: -1px;
	overflow: hidden;
	clip: rect(0, 0, 0, 0);
	white-space: nowrap;
	border-width: 0;
}
</style>
