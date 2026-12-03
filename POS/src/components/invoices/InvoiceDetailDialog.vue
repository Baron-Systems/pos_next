<template>
	<Dialog
		v-model="show"
		:options="{ title: __('Invoice Details'), size: '5xl' }"
	>
		<template #body-content>
			<div v-if="loading" class="text-center py-12">
				<div class="animate-spin rounded-full h-10 w-10 border-b-2 border-brand mx-auto"></div>
				<p class="mt-3 text-sm text-pos-muted">{{ __('Loading invoice details...') }}</p>
			</div>

			<div v-else-if="invoiceData" class="flex flex-col gap-6">
				<!-- Invoice Header -->
				<div class="bg-gradient-to-r from-brand-soft to-brand-soft rounded-lg p-4 md:p-5 border border-brand/20">
					<div class="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
						<div class="flex-1">
							<div class="flex items-center gap-3 mb-2 flex-wrap">
								<h3 class="text-lg md:text-xl font-bold text-pos-fg">{{ invoiceData.name }}</h3>
								<span
									v-if="invoiceData.is_return"
									class="px-3 py-1 text-xs font-semibold rounded-full bg-danger-soft text-danger"
								>
									{{ __('Return Invoice') }}
								</span>
								<span
									v-else
									:class="[
										'px-3 py-1 text-xs font-semibold rounded-full',
										getInvoiceStatusColor(invoiceData)
									]"
								>
									{{ __(invoiceData.status) }}
								</span>
							</div>
							<div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
								<div class="text-start">
									<span class="text-pos-muted">{{ __('Customer:') }}</span>
									<span class="ms-2 font-semibold text-pos-fg">{{ invoiceData.customer_name || invoiceData.customer }}</span>
								</div>
								<div class="text-start">
									<span class="text-pos-muted">{{ __('Date:') }}</span>
									<span class="ms-2 font-medium text-pos-fg">{{ formatDate(invoiceData.posting_date) }} {{ formatTime(invoiceData.posting_time) }}</span>
								</div>
								<div v-if="invoiceData.return_against" class="text-start">
									<span class="text-pos-muted">{{ __('Return Against:') }}</span>
									<span class="ms-2 font-medium text-pos-fg">{{ invoiceData.return_against }}</span>
								</div>
							</div>
						</div>
						<div class="text-start sm:text-end">
							<div class="text-xs text-pos-muted mb-1">{{ __('Grand Total') }}</div>
							<div class="text-xl md:text-2xl font-bold text-brand-link">
								{{ formatCurrency(invoiceData.grand_total) }}
							</div>
						</div>
					</div>
				</div>

				<!-- Credit Sale Return Notice -->
				<div v-if="invoiceData.is_return && isCreditSaleReturn" class="bg-gradient-to-r rtl:bg-gradient-to-l from-brand-soft to-brand-soft rounded-lg p-4 border border-brand/20">
					<div class="flex flex-row-reverse items-start gap-3">
						<div class="w-8 h-8 rounded-full bg-brand/15 flex items-center justify-center flex-shrink-0">
							<svg class="w-4 h-4 text-brand-link" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
							</svg>
						</div>
						<div class="text-end flex-1">
							<h4 class="text-sm font-semibold text-brand-link">{{ __('Credit Sale Return') }}</h4>
							<p class="text-xs text-brand-link mt-1">
								{{ __('This return was against a Pay on Account invoice. The accounts receivable balance has been reversed. No cash refund was processed.') }}
							</p>
						</div>
					</div>
				</div>

				<!-- Pay on Account Notice (for original credit sales) -->
				<div v-else-if="!invoiceData.is_return && isCreditSale" class="bg-gradient-to-r rtl:bg-gradient-to-l from-warning-soft to-warning-soft rounded-lg p-4 border border-warning/20">
					<div class="flex flex-row-reverse items-start gap-3">
						<div class="w-8 h-8 rounded-full bg-warning/15 flex items-center justify-center flex-shrink-0">
							<svg class="w-4 h-4 text-warning" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
							</svg>
						</div>
						<div class="text-end flex-1">
							<h4 class="text-sm font-semibold text-warning">{{ __('Pay on Account') }}</h4>
							<p class="text-xs text-warning mt-1">
								{{ __('This invoice was sold on credit. The customer owes the full amount.') }}
							</p>
						</div>
					</div>
				</div>

				<!-- Items Section -->
				<div>
					<h4 class="text-sm font-semibold text-pos-fg mb-3 flex items-center">
						<svg class="w-4 h-4 me-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
						</svg>
						{{ __('Items') }}
					</h4>
					<!-- Mobile Cards View -->
					<div class="md:hidden flex flex-col gap-3">
						<div
							v-for="(item, idx) in invoiceData.items"
							:key="idx"
							class="bg-pos-card border border-pos-line rounded-lg p-3"
						>
							<!-- Item Name & Amount Row -->
							<div class="flex items-center justify-between gap-3 mb-2">
								<div class="flex-1 min-w-0 text-center">
									<div class="text-sm font-semibold text-pos-fg">{{ item.item_name }}</div>
									<div class="text-xs text-pos-muted">{{ item.item_code }}</div>
								</div>
							</div>
							<!-- Details Grid -->
							<div class="grid grid-cols-3 gap-2 text-center border-t border-pos-line pt-2">
								<div>
									<div class="text-xs text-pos-muted">{{ __('Qty') }}</div>
									<div class="text-sm font-medium text-pos-fg">{{ item.quantity }}</div>
								</div>
								<div>
									<div class="text-xs text-pos-muted">{{ __('Rate') }}</div>
									<div class="text-sm font-medium text-pos-fg">{{ formatCurrency(item.rate) }}</div>
								</div>
								<div>
									<div class="text-xs text-pos-muted">{{ __('Amount') }}</div>
									<div class="text-sm font-semibold text-pos-fg">{{ formatCurrency(item.amount) }}</div>
								</div>
							</div>
							<!-- Discount Row (if applicable) -->
							<div v-if="item.discount_percentage" class="text-center text-xs text-warning mt-2 pt-2 border-t border-pos-line">
								{{ __('Discount:') }} {{ item.discount_percentage }}%
							</div>
						</div>
					</div>
					<!-- Desktop Table View -->
					<div class="hidden md:block border border-pos-line rounded-lg overflow-hidden">
						<table class="min-w-full divide-y divide-pos-line">
							<thead class="bg-pos-bg">
								<tr>
									<th class="px-4 py-3 text-center text-xs font-semibold text-pos-muted uppercase tracking-wider">{{ __('Item') }}</th>
									<th class="px-4 py-3 text-center text-xs font-semibold text-pos-muted uppercase tracking-wider">{{ __('Qty') }}</th>
									<th class="px-4 py-3 text-center text-xs font-semibold text-pos-muted uppercase tracking-wider">{{ __('Rate') }}</th>
									<th class="px-4 py-3 text-center text-xs font-semibold text-pos-muted uppercase tracking-wider">{{ __('Discount') }}</th>
									<th class="px-4 py-3 text-center text-xs font-semibold text-pos-muted uppercase tracking-wider">{{ __('Amount') }}</th>
								</tr>
							</thead>
							<tbody class="bg-pos-card divide-y divide-pos-line">
								<tr v-for="(item, idx) in invoiceData.items" :key="idx" class="hover:bg-pos-bg">
									<td class="px-4 py-3 text-center">
										<div class="text-sm font-medium text-pos-fg">{{ item.item_name }}</div>
										<div class="text-xs text-pos-muted">{{ item.item_code }}</div>
									</td>
									<td class="px-4 py-3 text-center text-sm text-pos-fg">{{ item.quantity }}</td>
									<td class="px-4 py-3 text-center text-sm text-pos-fg">{{ formatCurrency(item.rate) }}</td>
									<td class="px-4 py-3 text-center text-sm text-pos-muted">
										{{ item.discount_percentage ? `${item.discount_percentage}%` : '-' }}
									</td>
									<td class="px-4 py-3 text-center text-sm font-semibold text-pos-fg">{{ formatCurrency(item.amount) }}</td>
								</tr>
							</tbody>
						</table>
					</div>
				</div>

				<!-- Totals Section -->
				<div class="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6">
					<!-- Payment Info -->
					<div v-if="invoiceData.payments && invoiceData.payments.length > 0">
						<h4 class="text-sm font-semibold text-pos-fg mb-3 flex items-center">
							<svg class="w-4 h-4 me-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z"/>
							</svg>
							{{ __('Payments') }}
						</h4>
						<div class="flex flex-col gap-2">
							<div
								v-for="(payment, idx) in invoiceData.payments"
								:key="idx"
								class="flex justify-between items-center p-3 bg-success-soft border border-success/20 rounded-lg"
							>
								<div class="text-start">
									<div class="text-sm font-medium text-pos-fg">{{ payment.mode_of_payment }}</div>
									<div v-if="payment.account" class="text-xs text-pos-muted">{{ payment.account }}</div>
								</div>
								<div class="text-sm font-semibold text-success">{{ formatCurrency(payment.amount) }}</div>
							</div>
						</div>
					</div>

					<!-- Summary -->
					<div>
						<h4 class="text-sm font-semibold text-pos-fg mb-3 text-start">{{ __('Summary') }}</h4>
						<div class="flex flex-col gap-2 bg-pos-bg p-4 rounded-lg border border-pos-line">
							<div class="flex justify-between text-sm">
								<span class="text-pos-muted">{{ __('Net Total:') }}</span>
								<span class="font-medium text-pos-fg">{{ formatCurrency(invoiceData.net_total || invoiceData.total) }}</span>
							</div>
							<div v-if="invoiceData.total_taxes_and_charges" class="flex justify-between text-sm">
								<span class="text-pos-muted">{{ __('Taxes:') }}</span>
								<span class="font-medium text-pos-fg">{{ formatCurrency(invoiceData.total_taxes_and_charges) }}</span>
							</div>
							<div v-if="invoiceData.discount_amount" class="flex justify-between text-sm">
								<span class="text-pos-muted">{{ __('Discount:') }}</span>
								<span class="font-medium text-danger">-{{ formatCurrency(invoiceData.discount_amount) }}</span>
							</div>
							<div class="pt-2 border-t border-pos-muted/30 flex justify-between">
								<span class="font-semibold text-pos-fg">{{ __('Grand Total:') }}</span>
								<span class="font-bold text-lg text-brand-link">{{ formatCurrency(invoiceData.grand_total) }}</span>
							</div>
							<div v-if="invoiceData.paid_amount" class="flex justify-between text-sm">
								<span class="text-pos-muted">{{ __('Paid Amount:') }}</span>
								<span class="font-semibold text-success">{{ formatCurrency(invoiceData.paid_amount) }}</span>
							</div>
							<!-- For return invoices with negative outstanding (credit to customer) -->
							<div v-if="invoiceData.is_return && invoiceData.outstanding_amount < 0" class="flex justify-between text-sm">
								<span class="text-pos-muted">{{ __('Customer Credit:') }}</span>
								<span class="font-semibold text-brand-link">{{ formatCurrency(Math.abs(invoiceData.outstanding_amount)) }}</span>
							</div>
							<!-- For regular invoices with outstanding (customer owes) -->
							<div v-else-if="invoiceData.outstanding_amount && invoiceData.outstanding_amount > 0" class="flex justify-between text-sm">
								<span class="text-pos-muted">{{ __('Outstanding:') }}</span>
								<span class="font-semibold text-warning">{{ formatCurrency(invoiceData.outstanding_amount) }}</span>
							</div>
						</div>
					</div>
				</div>

				<!-- Additional Info -->
				<div v-if="invoiceData.remarks" class="bg-pos-bg p-4 rounded-lg border border-pos-line">
					<h4 class="text-sm font-semibold text-pos-fg mb-2 text-start">{{ __('Remarks') }}</h4>
					<p class="text-sm text-pos-muted text-start">{{ invoiceData.remarks }}</p>
				</div>
			</div>

			<div v-else class="text-center py-12">
				<svg class="mx-auto h-12 w-12 text-pos-muted/70" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
				</svg>
				<p class="mt-2 text-sm text-pos-muted">{{ __('Failed to load invoice details') }}</p>
			</div>
		</template>
		<template #actions>
			<div class="flex justify-between items-center w-full">
				<Button variant="subtle" @click="show = false">
					{{ __('Close') }}
				</Button>
				<div class="flex items-center gap-2">
					<Button
						variant="outline"
						:class="[
							'text-success border-success',
							customerWhatsApp ? 'hover:bg-success-soft' : 'opacity-50 cursor-not-allowed',
						]"
						@click="handleWhatsApp"
					>
						<template #prefix>
							<svg class="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
								<path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.134 1.585 5.929L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
							</svg>
						</template>
						{{ __('WhatsApp') }}
					</Button>
					<Button @click="handlePrint">
						<template #prefix>
							<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z"/>
							</svg>
						</template>
						{{ __('Print') }}
					</Button>
				</div>
			</div>
		</template>
	</Dialog>
</template>

<script setup>
import { useFormatters } from "@/composables/useFormatters"
import { useToast } from "@/composables/useToast"
import { formatCurrency as formatCurrencyUtil } from "@/utils/currency"
import { getInvoiceStatusColor } from "@/utils/invoice"
import { logger } from "@/utils/logger"
import { Button, Dialog, call } from "frappe-ui"
import { ref, watch, nextTick, computed } from "vue"

const log = logger.create('InvoiceDetailDialog')
const { formatDate, formatTime } = useFormatters()
const { showWarning } = useToast()

const props = defineProps({
	modelValue: Boolean,
	invoiceName: String,
	posProfile: String,
	currency: {
		type: String,
		default: "USD",
	},
})

function formatCurrency(amount) {
	return formatCurrencyUtil(Number.parseFloat(amount || 0), props.currency)
}

const emit = defineEmits(["update:modelValue", "print-invoice"])

const show = ref(props.modelValue)
const loading = ref(false)
const invoiceData = ref(null)
const originalInvoiceData = ref(null) // For return invoices - stores the original invoice

// Computed: Check if this is a credit sale (Pay on Account - no payments, full outstanding)
const isCreditSale = computed(() => {
	if (!invoiceData.value) return false
	const hasNoPayments = !invoiceData.value.payments || invoiceData.value.payments.length === 0
	const totalPaid = invoiceData.value.payments?.reduce((sum, p) => sum + Math.abs(p.amount || 0), 0) || 0
	const grandTotal = Math.abs(invoiceData.value.grand_total || 0)
	const outstanding = Math.abs(invoiceData.value.outstanding_amount || 0)
	// Credit sale if no payments and outstanding equals grand total
	return hasNoPayments || (totalPaid < 0.01 && Math.abs(outstanding - grandTotal) < 0.01)
})

// Computed: Check if this is a credit sale return (checks original invoice payments)
const isCreditSaleReturn = computed(() => {
	if (!invoiceData.value || !invoiceData.value.is_return) return false
	// For returns, check the ORIGINAL invoice to determine if it was a credit sale
	// If original invoice data is available, use it; otherwise fall back to current logic
	const sourceInvoice = originalInvoiceData.value || invoiceData.value
	const hasNoPayments = !sourceInvoice.payments || sourceInvoice.payments.length === 0
	const totalPaid = sourceInvoice.payments?.reduce((sum, p) => sum + Math.abs(p.amount || 0), 0) || 0
	const grandTotal = Math.abs(sourceInvoice.grand_total || 0)
	// Credit sale if original invoice had no payments or very small payment
	return hasNoPayments || (totalPaid < 0.01 && grandTotal > 0.01)
})

// Computed: Customer WhatsApp/mobile number, normalized for wa.me.
// Uses the same convention as CustomerPaymentDialog: keep digits/+, default to +970.
const customerWhatsApp = computed(() => {
	if (!invoiceData.value) return ""
	const raw = invoiceData.value.customer_mobile_no || invoiceData.value.customer_mobile || ""
	if (!raw) return ""
	let phone = raw.replace(/[^\d+]/g, "")
	if (!phone.startsWith("+")) {
		phone = "+970" + phone.replace(/^0+/, "")
	}
	return phone.replace(/\D/g, "")
})

watch(
	() => props.modelValue,
	(val) => {
		show.value = val
		if (val && props.invoiceName) {
			loadInvoiceDetails()
		}
	},
)

watch(show, async (val) => {
	emit("update:modelValue", val)
	if (!val) {
		// Clear data when closing
		invoiceData.value = null
	} else {
		// Ensure dialog appears above other dialogs
		await nextTick()
		const dialogs = document.querySelectorAll('.modal-container, .modal-backdrop')
		dialogs.forEach(dialog => {
			const title = dialog.querySelector('[class*="title"]')
			if (title && title.textContent?.includes('Invoice Details')) {
				dialog.style.zIndex = '400'
			}
		})
	}
})

async function loadInvoiceDetails() {
	if (!props.invoiceName) return

	loading.value = true
	originalInvoiceData.value = null // Reset original invoice data
	try {
		const result = await call("pos_next.api.invoices.get_invoice", {
			invoice_name: props.invoiceName,
		})

		// Map server 'qty' to 'quantity' for internal consistency
		if (result && result.items) {
			result.items = result.items.map((item) => ({
				...item,
				quantity: item.qty,
			}))
		}
		invoiceData.value = result

		// If this is a return invoice, also load the original invoice to check payment status
		if (result && result.is_return && result.return_against) {
			try {
				const originalResult = await call("pos_next.api.invoices.get_invoice", {
					invoice_name: result.return_against,
				})
				originalInvoiceData.value = originalResult
			} catch (originalError) {
				log.warn("Could not load original invoice details:", originalError)
				// Don't fail the whole operation if original invoice can't be loaded
			}
		}
	} catch (error) {
		log.error("Error loading invoice details:", error)
		invoiceData.value = null
		originalInvoiceData.value = null
	} finally {
		loading.value = false
	}
}

function handlePrint() {
	if (!invoiceData.value) return
	emit("print-invoice", invoiceData.value)
}

function handleWhatsApp() {
	if (!invoiceData.value) return

	if (!customerWhatsApp.value) {
		showWarning(__("This customer has no stored WhatsApp/mobile number."))
		return
	}

	const companyName = invoiceData.value.company || ""
	const customerName = invoiceData.value.customer_name || invoiceData.value.customer || ""
	const invoiceName = invoiceData.value.name || ""
	const invoiceDate = formatDate(invoiceData.value.posting_date)
	const grandTotal = formatCurrency(invoiceData.value.grand_total || 0)

	const itemsText = (invoiceData.value.items || [])
		.map((item) => {
			const qty = item.quantity || item.qty || 1
			const amount = formatCurrency(item.amount || 0)
			return `• ${item.item_name} × ${qty} = ${amount}`
		})
		.join("\n")

	const messageLines = [
		companyName ? `${companyName} ترحب بكم` : "مرحباً بكم",
		`مرحباً ${customerName}`,
		"",
		"تفاصيل فاتورتك:",
		`رقم الفاتورة: ${invoiceName}`,
		`التاريخ: ${invoiceDate}`,
		"الأصناف:",
		itemsText,
		`الإجمالي الكلي: ${grandTotal}`,
		"",
		"شكراً لتعاملكم معنا",
	]
	const message = messageLines.filter(Boolean).join("\n")

	const url = `https://wa.me/${customerWhatsApp.value}?text=${encodeURIComponent(message)}`
	window.open(url, "_blank")
}
</script>

