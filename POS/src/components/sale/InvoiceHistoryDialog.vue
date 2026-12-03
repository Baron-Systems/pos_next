<template>
	<Dialog
		v-model="show"
		:options="{ title: __('Invoice History'), size: '5xl' }"
		@after-leave="$emit('after-leave')"
	>
		<template #body-content>
			<div class="flex flex-col gap-4">
				<!-- Filters -->
				<div class="flex items-center gap-2">
					<div class="flex-1">
						<Input
							v-model="searchTerm"
							type="text"
							:placeholder="__('Search by invoice number or customer...')"
							@input="searchInvoices"
						>
							<template #prefix>
								<svg class="h-4 w-4 text-pos-muted/70" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
								</svg>
							</template>
						</Input>
					</div>
					<select
						v-model.number="pageSize"
						@change="loadInvoices"
						class="border border-pos-muted/30 rounded-lg px-2 py-2 text-sm bg-pos-card focus:ring-2 focus:ring-brand focus:border-brand"
					>
						<option :value="30">30</option>
						<option :value="50">50</option>
						<option :value="100">100</option>
						<option :value="0">الكل</option>
					</select>
					<Button
						variant="subtle"
						@click="loadInvoices"
						:loading="invoicesResource.loading"
						:title="__('Refresh')"
					>
						<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
						</svg>
					</Button>
				</div>

				<!-- Invoices List -->
				<div v-if="invoicesResource.loading" class="text-center py-8">
					<div class="animate-spin rounded-full h-8 w-8 border-b-2 border-brand mx-auto"></div>
					<p class="mt-3 text-xs text-pos-muted">{{ __('Loading invoices...') }}</p>
				</div>

				<div v-else-if="filteredInvoices.length === 0" class="text-center py-8">
					<svg class="mx-auto h-12 w-12 text-pos-muted/70" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
					</svg>
					<p class="mt-2 text-sm text-pos-muted">{{ __('No invoices found') }}</p>
				</div>

				<div v-else class="flex flex-col gap-2 max-h-96 overflow-y-auto pe-2">
					<div
						v-for="invoice in filteredInvoices"
						:key="invoice.name"
						class="bg-pos-card border border-pos-line rounded-lg p-3 hover:shadow-md transition-all"
					>
						<div class="flex items-start justify-between gap-3">
							<!-- Invoice Info (Start Side) -->
							<div class="flex-1 min-w-0">
								<div class="flex items-center gap-2 mb-1 flex-wrap">
									<h4 class="text-sm font-semibold text-pos-fg">
										{{ invoice.name }}
									</h4>
									<!-- Show Return badge (red) if it's a return invoice -->
									<span
										v-if="invoice.is_return"
										class="text-xs px-2 py-0.5 rounded-full font-medium bg-danger-soft text-danger"
									>
										{{ __('Return') }}
									</span>
									<!-- Otherwise show regular status badge -->
									<span
										v-else
										:class="[
											'text-xs px-2 py-0.5 rounded-full font-medium',
											getInvoiceStatusColor(invoice)
										]"
									>
										{{ __(invoice.status) }}
									</span>
								</div>
								<p class="text-xs text-pos-muted text-start">{{ invoice.customer_name }}</p>
								<p class="text-xs text-pos-muted text-start">{{ formatDateTime(invoice.posting_date, invoice.posting_time) }}</p>
							</div>

							<!-- Amount & Actions (End Side) -->
							<div class="flex-shrink-0 flex flex-col items-end">
								<p class="text-sm font-bold text-pos-fg text-end">
									{{ formatCurrency(invoice.grand_total) }}
								</p>
								<div class="flex items-center gap-1 mt-2">
									<button
										@click="viewInvoice(invoice)"
										class="p-1.5 hover:bg-brand-soft rounded transition-colors"
										:title="__('View Details')"
									>
										<svg class="w-4 h-4 text-brand-link" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
										</svg>
									</button>
									<button
										@click="printInvoice(invoice)"
										class="p-1.5 hover:bg-success-soft rounded transition-colors"
										:title="__('Print')"
									>
										<svg class="w-4 h-4 text-success" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z"/>
										</svg>
									</button>
									<button
										v-if="!invoice.is_return"
										@click="copyInvoice(invoice)"
										class="p-1.5 hover:bg-teal-50 rounded transition-colors"
										:title="__('Copy Items to Cart')"
									>
										<svg class="w-4 h-4 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/>
										</svg>
									</button>
									<button
										v-if="invoice.docstatus === 1 && !invoice.is_return"
										@click="createReturn(invoice)"
										class="p-1.5 hover:bg-warning-soft rounded transition-colors"
										:title="__('Create Return')"
									>
										<svg class="w-4 h-4 text-warning" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h10a8 8 0 018 8v2M3 10l6 6m-6-6l6-6"/>
										</svg>
									</button>
								</div>
							</div>
						</div>
					</div>
				</div>

			</div>
		</template>
		<template #actions>
			<Button variant="subtle" @click="show = false">
				{{ __('Close') }}
			</Button>
		</template>
	</Dialog>
</template>

<script setup>
import { useToast } from "@/composables/useToast"
import { formatCurrency as formatCurrencyUtil } from "@/utils/currency"
import { getInvoiceStatusColor } from "@/utils/invoice"
import { Button, Dialog, Input, createResource } from "frappe-ui"
import { computed, ref, watch } from "vue"

const { showError } = useToast()

const props = defineProps({
	modelValue: Boolean,
	posProfile: String,
	currency: {
		type: String,
		default: "USD",
	},
})

function formatCurrency(amount) {
	return formatCurrencyUtil(Number.parseFloat(amount || 0), props.currency)
}

const emit = defineEmits([
	"update:modelValue",
	"create-return",
	"view-invoice",
	"print-invoice",
	"copy-invoice",
	"after-leave",
])

const show = ref(props.modelValue)
const invoices = ref([])
const searchTerm = ref("")
const pageSize = ref(30)

// Create resource for loading invoices
const invoicesResource = createResource({
	url: "frappe.client.get_list",
	makeParams() {
		return {
			doctype: "Sales Invoice",
			filters: {
				is_pos: 1,
				...(props.posProfile && { pos_profile: props.posProfile }),
			},
			fields: [
				"name",
				"customer",
				"customer_name",
				"posting_date",
				"posting_time",
				"grand_total",
				"status",
				"docstatus",
				"is_return",
			],
			order_by: "creation desc",
			limit_start: 0,
			limit_page_length: pageSize.value === 0 ? 100000 : Number(pageSize.value),
		}
	},
	auto: false,
	onSuccess(data) {
		console.log("Invoices loaded:", data)
		if (data && Array.isArray(data)) {
			// For simplicity, show item count as 0 initially
			invoices.value = data.map((inv) => ({
				...inv,
				items_count: 0,
			}))
		}
	},
	onError(error) {
		console.error("Error loading invoices:", error)
		showError(__("Failed to load invoices"))
	},
})

watch(
	() => props.modelValue,
	(val) => {
		show.value = val
		if (val && props.posProfile) {
			invoicesResource.reload()
		}
	},
)

watch(show, (val) => {
	emit("update:modelValue", val)
})

watch(pageSize, () => {
	if (show.value && props.posProfile) {
		invoicesResource.reload()
	}
})

const filteredInvoices = computed(() => {
	if (!searchTerm.value) return invoices.value

	const term = searchTerm.value.toLowerCase()
	return invoices.value.filter(
		(inv) =>
			inv.name.toLowerCase().includes(term) ||
			inv.customer_name?.toLowerCase().includes(term),
	)
})

function loadInvoices() {
	if (props.posProfile) {
		invoicesResource.reload()
	}
}

function searchInvoices() {
	// Debounced search - already filtered by computed property
}

function viewInvoice(invoice) {
	emit("view-invoice", invoice)
}

function printInvoice(invoice) {
	emit("print-invoice", invoice)
}

function createReturn(invoice) {
	emit("create-return", invoice)
	show.value = false
}

function copyInvoice(invoice) {
	emit("copy-invoice", invoice)
	show.value = false
}

function formatDateTime(date, time) {
	const dateStr = new Date(date).toLocaleDateString("en-US", {
		month: "short",
		day: "numeric",
		year: "numeric",
	})
	if (time) {
		return `${dateStr} ${time}`
	}
	return dateStr
}
</script>
