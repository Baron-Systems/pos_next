<template>
  <Dialog v-model="open" :options="{ title: __('Close POS Shift'), size: '4xl' }" @after-leave="$emit('after-leave')">
    <template #body-content>
      <div class="flex flex-col gap-3 md:gap-6">
        <div v-if="closingDataResource.loading" class="text-center py-8 md:py-12">
          <div class="inline-block animate-spin rounded-full h-12 w-12 md:h-16 md:w-16 border-b-4 border-brand"></div>
          <p class="mt-3 md:mt-4 text-base md:text-lg font-medium text-pos-muted">{{ __('Loading shift data...') }}</p>
          <p class="text-xs md:text-sm text-pos-muted">{{ __('Calculating totals and reconciliation...') }}</p>
        </div>

        <div v-else-if="closingData" class="flex flex-col gap-3 md:gap-6">
          <!-- Shift Summary Header (hidden in entry mode when hideExpectedAmount is enabled) -->
          <div v-if="shouldShowSummary" class="bg-pos-card border border-pos-line rounded-lg p-3 md:p-6 shadow-sm">
            <div class="flex flex-col sm:flex-row justify-start items-start gap-3 mb-3 md:mb-6">
              <div class="flex-1">
                <h3 class="text-start text-sm md:text-base font-medium text-pos-fg">{{ closingData.pos_profile }}</h3>
                <p class="text-start text-xs md:text-sm text-pos-muted mt-1">{{ formatDateTime(closingData.period_start_date) }}</p>
              </div>
              <div class="text-start sm:text-end">
                <div class="text-start text-xs text-pos-muted uppercase">{{ __('Duration') }}</div>
                <div class="text-base md:text-lg font-semibold text-pos-fg">{{ getShiftDuration() }}</div>
              </div>
            </div>

            <!-- Key Metrics Grid -->
            <div class="grid grid-cols-2 md:grid-cols-4 gap-2 md:gap-4">
              <!-- Gross Sales (before returns) -->
              <div class="text-start bg-brand-soft border border-brand/20 rounded-lg p-3 md:p-4">
                <div class="text-brand-link text-xs uppercase font-medium mb-1">{{ __('Gross Sales') }}</div>
                <div class="text-lg md:text-2xl font-bold text-brand-link mb-0.5 md:mb-1 truncate">{{ formatCurrency(grossSales) }}</div>
                <div class="text-brand-link text-xs">{{ __('{0} invoices', [closingData.sales_count || salesInvoiceCount]) }}</div>
              </div>

              <!-- Returns -->
              <div v-if="hasReturns" class="text-start bg-danger-soft border border-danger/20 rounded-lg p-3 md:p-4">
                <div class="text-danger text-xs uppercase font-medium mb-1">{{ __('Returns') }}</div>
                <div class="text-lg md:text-2xl font-bold text-danger mb-0.5 md:mb-1 truncate">-{{ formatCurrency(closingData.returns_total) }}</div>
                <div class="text-danger text-xs">{{ __('{0} returns', [closingData.returns_count]) }}</div>
              </div>

              <!-- Net Sales (after returns) -->
              <div class="text-start bg-success-soft border border-success/20 rounded-lg p-3 md:p-4">
                <div class="text-success text-xs uppercase font-medium mb-1">{{ __('Net Sales') }}</div>
                <div class="text-lg md:text-2xl font-bold text-success mb-0.5 md:mb-1 truncate">{{ formatCurrency(closingData.grand_total) }}</div>
                <div class="text-success text-xs">{{ __('After returns') }}</div>
              </div>

              <!-- Total Cash Sales -->
              <div class="text-start bg-pos-bg border border-pos-line rounded-lg p-3 md:p-4">
                <div class="text-pos-muted text-xs uppercase font-medium mb-1">{{ __('اجمالي المبيعات النقدية') }}</div>
                <div class="text-lg md:text-2xl font-bold text-pos-fg mb-0.5 md:mb-1 truncate">{{ formatCurrency(totalCashSales) }}</div>
                <div class="text-pos-muted text-xs">{{ __('المبيعات النقدية') }}</div>
              </div>
            </div>
          </div>

          <!-- No Sales Warning (hidden in entry mode when hideExpectedAmount is enabled) -->
          <div v-if="shouldShowSummary && invoiceCount === 0" class="bg-warning-soft border border-warning/20 rounded-lg p-3 md:p-4">
            <div class="flex items-start gap-2 md:gap-3">
              <div class="flex-shrink-0">
                <svg class="h-4 w-4 md:h-5 md:w-5 text-warning" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                </svg>
              </div>
              <div>
                <h3 class="text-xs md:text-sm font-medium text-warning">{{ __('No Sales During This Shift') }}</h3>
                <p class="text-xs md:text-sm text-warning mt-1 md:mt-2">
                  {{ __('No invoices were created. Closing amounts should match opening amounts.') }}
                </p>
              </div>
            </div>
          </div>

          <!-- Shift Notes -->
          <div v-if="hasShiftNotes" class="bg-pos-card border border-warning/20 rounded-xl overflow-hidden shadow-sm">
            <div class="px-4 py-3 md:px-6 md:py-4 bg-warning-soft border-b border-warning/20">
              <div class="flex items-center justify-between">
                <div class="flex items-center gap-2">
                  <div class="w-8 h-8 bg-warning-soft rounded-full flex items-center justify-center">
                    <svg class="h-4 w-4 text-warning" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
                    </svg>
                  </div>
                  <div>
                    <h3 class="text-sm md:text-lg font-semibold text-pos-fg">{{ __('ملاحظات الوردية') }}</h3>
                    <p class="text-xs md:text-sm text-pos-muted">{{ __('{0} ملاحظة محفوظة', [shiftNotesCount]) }}</p>
                  </div>
                </div>
              </div>
            </div>
            <div class="p-4 md:p-6">
              <div class="flex flex-col gap-3">
                <div
                  v-for="(note, idx) in closingData.shift_notes"
                  :key="idx"
                  class="bg-warning-soft/60 border border-warning/20 rounded-xl p-4"
                >
                  <div class="flex items-start gap-3">
                    <div class="w-2 h-2 rounded-full bg-warning/70 mt-2 flex-shrink-0"></div>
                    <div class="flex-1">
                      <h4 class="text-sm md:text-base font-semibold text-pos-fg mb-1">{{ note.title }}</h4>
                      <p v-if="note.description" class="text-xs md:text-sm text-pos-fg leading-relaxed whitespace-pre-wrap">{{ note.description }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Invoice Details (Collapsible) (hidden in entry mode when hideExpectedAmount is enabled) -->
          <div v-if="shouldShowSummary && invoiceCount > 0" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <button
              @click="showInvoiceDetails = !showInvoiceDetails"
              :aria-label="`${showInvoiceDetails ? 'Hide' : 'Show'} invoice details for ${invoiceCount} transactions`"
              :aria-expanded="showInvoiceDetails"
              class="w-full px-3 py-3 md:px-6 md:py-4 flex items-center justify-between hover:bg-pos-bg transition-colors"
            >
              <div class="text-start">
                <h3 class="text-sm md:text-lg font-medium text-pos-fg">{{ __('Invoice Details') }}</h3>
                <p class="text-xs md:text-sm text-pos-muted">{{ __('{0} transactions • {1}', [
                  invoiceCount,
                  formatCurrency(closingData.grand_total)
                ]) }}</p>
              </div>
              <svg
                :class="['h-4 w-4 md:h-5 md:w-5 text-pos-muted/70 transition-transform', showInvoiceDetails ? 'transform rotate-180' : '']"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </button>

            <div v-show="showInvoiceDetails" class="border-t border-pos-line">
              <!-- Invoice display limit filter -->
              <div class="flex items-center justify-between gap-2 p-3 md:p-4 bg-pos-bg border-b border-pos-line">
                <span class="text-xs md:text-sm text-pos-muted">
                  {{ __('Showing {0} of {1} invoices', [displayedInvoices.length, invoiceCount]) }}
                </span>
                <div class="flex items-center gap-2">
                  <label for="invoice-display-limit" class="text-xs md:text-sm text-pos-muted">{{ __('Show') }}</label>
                  <select
                    id="invoice-display-limit"
                    v-model="invoiceDisplayLimit"
                    class="text-xs md:text-sm border-pos-muted/30 rounded-md shadow-sm focus:ring-brand focus:border-brand"
                  >
                    <option v-for="option in invoiceDisplayOptions" :key="option" :value="option">
                      {{ option === 'all' ? __('All') : option }}
                    </option>
                  </select>
                </div>
              </div>

              <!-- Mobile Card View -->
              <div class="md:hidden divide-y divide-pos-line">
                <div v-for="(invoice, idx) in displayedInvoices" :key="idx"
                     :class="['p-3', invoice.is_return ? 'bg-danger-soft hover:bg-danger-soft' : 'hover:bg-pos-bg']">
                  <div class="flex justify-between items-start mb-2">
                    <div class="flex items-center gap-2">
                      <span :class="['text-xs font-medium', invoice.is_return ? 'text-danger' : 'text-pos-fg']">
                        {{ invoice.pos_invoice || invoice.sales_invoice || __('N/A') }}
                      </span>
                      <span :class="['px-1.5 py-0.5 text-xs font-medium rounded', invoice.is_return ? 'bg-danger/15 text-danger' : 'bg-success/15 text-success']">
                        {{ (invoice.is_return ? __('Return') : __('Sale')) + ' / ' + __(invoice.payment_status || 'Debt') }}
                      </span>
                    </div>
                    <span :class="['text-sm font-semibold', invoice.is_return ? 'text-danger' : 'text-pos-fg']">
                      {{ formatCurrency(invoice.grand_total) }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center text-xs text-pos-muted">
                    <span>{{ invoice.customer }}</span>
                    <span class="text-pos-muted">{{ formatDateTime(getTransactionDateTime(invoice)) }}</span>
                  </div>
                </div>
                <div class="bg-pos-bg p-3">
                  <div class="flex justify-between items-center">
                    <span class="text-xs font-semibold text-pos-fg">{{ __('Net Total:') }}</span>
                    <span class="text-sm font-bold text-pos-fg">
                      {{ formatCurrency(closingData.grand_total) }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Desktop Table View -->
              <div class="hidden md:block overflow-x-auto">
                <table class="min-w-full divide-y divide-pos-line">
                  <thead class="bg-pos-bg">
                    <tr>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Invoice') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Type') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Customer') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Date & Time') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Amount') }}</th>
                    </tr>
                  </thead>
                  <tbody class="bg-pos-card divide-y divide-pos-line">
                    <tr v-for="(invoice, idx) in displayedInvoices" :key="idx"
                        :class="invoice.is_return ? 'bg-danger-soft hover:bg-danger-soft' : 'hover:bg-pos-bg'">
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span :class="['text-sm font-medium', invoice.is_return ? 'text-danger' : 'text-pos-fg']">
                          {{ invoice.pos_invoice || invoice.sales_invoice || __('N/A') }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span :class="['px-2 py-1 text-xs font-medium rounded', invoice.is_return ? 'bg-danger/15 text-danger' : 'bg-success-soft text-success']">
                          {{ (invoice.is_return ? __('Return') : __('Sale')) + ' / ' + __(invoice.payment_status || 'Debt') }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                        {{ invoice.customer }}
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                        {{ formatDateTime(getTransactionDateTime(invoice)) }}
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span :class="['text-sm font-semibold', invoice.is_return ? 'text-danger' : 'text-pos-fg']">
                          {{ formatCurrency(invoice.grand_total) }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                  <tfoot class="bg-pos-bg">
                    <tr>
                      <td colspan="4" class="px-6 py-4 text-start text-sm font-semibold text-pos-fg">
                        {{ __('Net Total:') }}
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap text-start">
                        <span class="text-base font-bold text-pos-fg">
                          {{ formatCurrency(closingData.grand_total) }}
                        </span>
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          </div>

          <!-- Customer Payments from POS (Collapsible) - Show in all modes -->
          <div v-if="hasCustomerPayments" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <button
              @click="showCustomerPayments = !showCustomerPayments"
              :aria-label="`${showCustomerPayments ? 'Hide' : 'Show'} customer payments for ${customerPaymentsCount} transactions`"
              :aria-expanded="showCustomerPayments"
              class="w-full px-3 py-3 md:px-6 md:py-4 flex items-center justify-between hover:bg-pos-bg transition-colors"
            >
              <div class="text-start">
                <h3 class="text-sm md:text-lg font-medium text-pos-fg">{{ __('Customer Payments from POS') }}</h3>
                <p class="text-xs md:text-sm text-pos-muted">{{ __('{0} payments • {1}', [
                  customerPaymentsCount,
                  formatCurrency(totalCustomerPayments)
                ]) }}</p>
              </div>
              <svg
                :class="['h-4 w-4 md:h-5 md:w-5 text-pos-muted/70 transition-transform', showCustomerPayments ? 'transform rotate-180' : '']"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </button>

            <div v-show="showCustomerPayments" class="border-t border-pos-line">
              <!-- Mobile Card View -->
              <div class="md:hidden divide-y divide-pos-line">
                <div v-for="(payment, idx) in customerPayments" :key="idx"
                     class="p-3 hover:bg-pos-bg bg-success-soft">
                  <div class="flex justify-between items-start mb-2">
                    <div class="flex items-center gap-2">
                      <span class="text-xs font-medium text-pos-fg">
                        {{ payment.payment_entry || __('N/A') }}
                      </span>
                      <span class="px-1.5 py-0.5 text-xs font-medium bg-success/15 text-success rounded">
                        {{ __('Payment') }}
                      </span>
                    </div>
                    <span class="text-sm font-semibold text-success">
                      {{ formatCurrency(payment.paid_amount) }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center text-xs text-pos-muted">
                    <span>{{ payment.customer }}</span>
                    <span class="text-pos-muted">{{ formatDateTime(getTransactionDateTime(payment)) }}</span>
                  </div>
                  <div class="mt-1 text-xs text-pos-muted">
                    {{ payment.mode_of_payment }}
                  </div>
                  <div class="mt-1 text-xs font-medium text-pos-fg">
                    {{ __('Party Type') }}: <span class="text-success bg-success-soft px-1.5 py-0.5 rounded">{{ payment.party_type || __('Customer') }}</span>
                  </div>
                </div>
                <div class="bg-pos-bg p-3">
                  <div class="flex justify-between items-center">
                    <span class="text-xs font-semibold text-pos-fg">{{ __('Total Payments:') }}</span>
                    <span class="text-sm font-bold text-pos-fg">
                      {{ formatCurrency(totalCustomerPayments) }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Desktop Table View -->
              <div class="hidden md:block overflow-x-auto">
                <table class="min-w-full divide-y divide-pos-line">
                  <thead class="bg-pos-bg">
                    <tr>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Payment Entry') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Party Type') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Party Name') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Mode of Payment') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Date & Time') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Amount') }}</th>
                    </tr>
                  </thead>
                  <tbody class="bg-pos-card divide-y divide-pos-line">
                    <tr v-for="(payment, idx) in customerPayments" :key="idx"
                        class="hover:bg-pos-bg bg-success-soft/30">
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="text-sm font-medium text-pos-fg">
                          {{ payment.payment_entry || __('N/A') }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="px-2 py-1 text-xs font-medium bg-success-soft text-success rounded">
                          {{ payment.party_type || __('Customer') }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                        {{ payment.customer }}
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="px-2 py-1 text-xs font-medium bg-success-soft text-success rounded">
                          {{ payment.mode_of_payment }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                        {{ formatDateTime(getTransactionDateTime(payment)) }}
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="text-sm font-semibold text-success">
                          {{ formatCurrency(payment.paid_amount) }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                  <tfoot class="bg-pos-bg">
                    <tr>
                      <td colspan="5" class="px-6 py-4 text-start text-sm font-semibold text-pos-fg">
                        {{ __('Total Payments:') }}
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap text-start">
                        <span class="text-base font-bold text-pos-fg">
                          {{ formatCurrency(totalCustomerPayments) }}
                        </span>
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          </div>

          <!-- Supplier Payments from POS (Collapsible) - Show only when supplier payments exist -->
          <div v-if="hasSupplierPayments" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <button
              @click="showSupplierPayments = !showSupplierPayments"
              :aria-label="`${showSupplierPayments ? 'Hide' : 'Show'} supplier payments for ${supplierPaymentsCount} transactions`"
              :aria-expanded="showSupplierPayments"
              class="w-full px-3 py-3 md:px-6 md:py-4 flex items-center justify-between hover:bg-pos-bg transition-colors"
            >
              <div class="text-start">
                <h3 class="text-sm md:text-lg font-medium text-pos-fg">{{ __('Supplier Payments from POS') }}</h3>
                <p class="text-xs md:text-sm text-pos-muted">{{ __('{0} payments • {1}', [
                  supplierPaymentsCount,
                  formatCurrency(totalSupplierPayments)
                ]) }}</p>
              </div>
              <svg
                :class="['h-4 w-4 md:h-5 md:w-5 text-pos-muted/70 transition-transform', showSupplierPayments ? 'transform rotate-180' : '']"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </button>

            <div v-show="showSupplierPayments" class="border-t border-pos-line">
              <!-- Mobile Card View -->
              <div class="md:hidden divide-y divide-pos-line">
                <div v-for="(payment, idx) in supplierPayments" :key="idx"
                     class="p-3 hover:bg-pos-bg bg-warning-soft">
                  <div class="flex justify-between items-start mb-2">
                    <div class="flex items-center gap-2">
                      <span class="text-xs font-medium text-pos-fg">
                        {{ payment.payment_entry || __('N/A') }}
                      </span>
                      <span class="px-1.5 py-0.5 text-xs font-medium bg-warning/15 text-warning rounded">
                        {{ __('Payment') }}
                      </span>
                    </div>
                    <span class="text-sm font-semibold text-warning">
                      {{ formatCurrency(payment.paid_amount) }}
                    </span>
                  </div>
                  <div class="flex justify-between items-center text-xs text-pos-muted">
                    <span>{{ payment.customer }}</span>
                    <span class="text-pos-muted">{{ formatDateTime(getTransactionDateTime(payment)) }}</span>
                  </div>
                  <div class="mt-1 text-xs text-pos-muted">
                    {{ payment.mode_of_payment }}
                  </div>
                  <div class="mt-1 text-xs font-medium text-pos-fg">
                    {{ __('Party Type') }}: <span class="text-warning bg-warning-soft px-1.5 py-0.5 rounded">{{ payment.party_type || __('Supplier') }}</span>
                  </div>
                </div>
                <div class="bg-pos-bg p-3">
                  <div class="flex justify-between items-center">
                    <span class="text-xs font-semibold text-pos-fg">{{ __('Total Payments:') }}</span>
                    <span class="text-sm font-bold text-pos-fg">
                      {{ formatCurrency(totalSupplierPayments) }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Desktop Table View -->
              <div class="hidden md:block overflow-x-auto">
                <table class="min-w-full divide-y divide-pos-line">
                  <thead class="bg-pos-bg">
                    <tr>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Payment Entry') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Party Type') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Party Name') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Mode of Payment') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Date & Time') }}</th>
                      <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Amount') }}</th>
                    </tr>
                  </thead>
                  <tbody class="bg-pos-card divide-y divide-pos-line">
                    <tr v-for="(payment, idx) in supplierPayments" :key="idx"
                        class="hover:bg-pos-bg bg-warning-soft/30">
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="text-sm font-medium text-pos-fg">
                          {{ payment.payment_entry || __('N/A') }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="px-2 py-1 text-xs font-medium bg-warning-soft text-warning rounded">
                          {{ payment.party_type || __('Supplier') }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                        {{ payment.customer }}
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="px-2 py-1 text-xs font-medium bg-warning-soft text-warning rounded">
                          {{ payment.mode_of_payment }}
                        </span>
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                        {{ formatDateTime(getTransactionDateTime(payment)) }}
                      </td>
                      <td class="text-start px-6 py-4 whitespace-nowrap">
                        <span class="text-sm font-semibold text-warning">
                          {{ formatCurrency(payment.paid_amount) }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                  <tfoot class="bg-pos-bg">
                    <tr>
                      <td colspan="5" class="px-6 py-4 text-start text-sm font-semibold text-pos-fg">
                        {{ __('Total Payments:') }}
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap text-start">
                        <span class="text-base font-bold text-pos-fg">
                          {{ formatCurrency(totalSupplierPayments) }}
                        </span>
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>
          </div>

          <!-- Shift Expenses (Collapsible) - Show only when shift expenses exist -->
          <div v-if="hasShiftExpenses" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <button
              @click="showShiftExpenses = !showShiftExpenses"
              :aria-label="`${showShiftExpenses ? 'Hide' : 'Show'} shift expenses for ${shiftExpensesCount} transactions`"
              :aria-expanded="showShiftExpenses"
              class="w-full px-3 py-3 md:px-6 md:py-4 flex items-center justify-between hover:bg-pos-bg transition-colors"
            >
              <div class="text-start">
                <h3 class="text-sm md:text-lg font-medium text-pos-fg">{{ __('مصاريف الوردية') }}</h3>
                <p class="text-xs md:text-sm text-pos-muted">{{ __('{0} مصروف • {1}', [shiftExpensesCount, formatCurrency(totalShiftExpenses)]) }}</p>
              </div>
              <svg
                :class="['h-4 w-4 md:h-5 md:w-5 text-pos-muted/70 transition-transform', showShiftExpenses ? 'transform rotate-180' : '']"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
              </svg>
            </button>

            <div v-show="showShiftExpenses" class="border-t border-pos-line overflow-x-auto">
              <table class="min-w-full divide-y divide-pos-line">
                <thead class="bg-pos-bg">
                  <tr>
                    <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('المصروف') }}</th>
                    <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('طريقة الدفع') }}</th>
                    <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('Date & Time') }}</th>
                    <th class="px-6 py-3 text-start text-xs font-medium text-pos-muted uppercase">{{ __('الحساب') }}</th>
                    <th class="px-6 py-3 text-end text-xs font-medium text-pos-muted uppercase">{{ __('المبلغ') }}</th>
                  </tr>
                </thead>
                <tbody class="bg-pos-card divide-y divide-pos-line">
                  <tr v-for="(expense, idx) in shiftExpenses" :key="idx"
                      class="hover:bg-pos-bg bg-danger-soft/30">
                    <td class="text-start px-6 py-4 whitespace-nowrap">
                      <div class="text-sm font-medium text-pos-fg">{{ expense.expense_name }}</div>
                      <div v-if="expense.expense_entry" class="text-xs text-pos-muted">{{ expense.expense_entry }}</div>
                    </td>
                    <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                      <span class="px-2 py-1 text-xs font-medium bg-danger-soft text-danger rounded">
                        {{ expense.mode_of_payment }}
                      </span>
                    </td>
                    <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                      {{ formatDateTime(getTransactionDateTime(expense)) }}
                    </td>
                    <td class="text-start px-6 py-4 whitespace-nowrap text-sm text-pos-muted">
                      {{ expense.expense_account }}
                    </td>
                    <td class="text-end px-6 py-4 whitespace-nowrap">
                      <span class="text-sm font-semibold text-danger">
                        -{{ formatCurrency(expense.amount) }}
                      </span>
                    </td>
                  </tr>
                </tbody>
                <tfoot class="bg-pos-bg">
                  <tr>
                    <td colspan="4" class="px-6 py-4 text-start text-sm font-semibold text-pos-fg">
                      {{ __('إجمالي المصاريف:') }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-end">
                      <span class="text-base font-bold text-danger">
                        -{{ formatCurrency(totalShiftExpenses) }}
                      </span>
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>

          <!-- Payment Reconciliation -->
          <div class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <div :class="[
              'px-3 py-3 md:px-6 md:py-4 border-b border-pos-line',
              hideExpectedAmount && showSuccessReport ? 'bg-success-soft border-success/20' : 'bg-pos-bg'
            ]">
              <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
                <div>
                  <div class="text-start flex items-center gap-2">
                    <h3 class="text-sm md:text-lg font-semibold text-pos-fg">{{ __('Payment Reconciliation') }}</h3>
                    <span v-if="hideExpectedAmount && showSuccessReport" class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-success-soft text-success">
                      {{ __('✓ Shift Closed') }}
                    </span>
                  </div>
                  <p class="text-xs md:text-sm text-pos-muted">
                    {{ reconciliationMessage }}
                  </p>
                </div>
                <div v-if="shouldShowSummary && getTotalDifference !== 0" class="text-start sm:text-end">
                  <div class="text-xs mb-1 text-pos-muted uppercase">{{ __('Total Variance') }}</div>
                  <div :class="[
                    'text-lg md:text-xl font-bold',
                    getTotalDifference > 0 ? 'text-brand-link' : 'text-danger'
                  ]">
                    {{ getTotalDifference > 0 ? '+' : '' }}{{ formatCurrency(Math.abs(getTotalDifference)) }}
                  </div>
                </div>
              </div>
            </div>

            <div class="p-3 md:p-6">
              <!-- ENTRY MODE: Simple blind input list (when hideExpectedAmount is enabled and not showing report) -->
              <div v-if="isInEntryMode" class="flex flex-col gap-3 md:gap-4">
                <div
                  v-for="(payment, idx) in closingData.payment_reconciliation"
                  :key="idx"
                  class="border border-pos-line rounded-lg p-3 md:p-4 bg-pos-card hover:border-pos-muted/30 transition-colors"
                >
                  <div class="flex items-center justify-between gap-3">
                    <!-- Payment Method Name with Icon -->
                    <div class="flex items-center gap-2 md:gap-3 flex-1">
                      <div :class="['rounded-lg p-1.5 md:p-2 flex-shrink-0', getPaymentIcon(payment.mode_of_payment).color]">
                        <span class="text-base md:text-xl">{{ getPaymentIcon(payment.mode_of_payment).icon }}</span>
                      </div>
                      <label :for="`payment-${idx}`" class="text-start text-sm md:text-base font-semibold text-pos-fg cursor-pointer">
                        {{ payment.mode_of_payment }}
                      </label>
                    </div>

                    <!-- Simple Input with Native Arrows -->
                    <div class="w-40 md:w-48">
                      <Input
                        :id="`payment-${idx}`"
                        :modelValue="payment.closing_amount"
                        @update:modelValue="(value) => updateClosingAmount(payment, value)"
                        type="number"
                        step="10"
                        min="0"
                        placeholder="0.00"
                        :disabled="submitResource.loading"
                        :aria-label="__('Enter actual amount for {0}', [payment.mode_of_payment])"
                        class="text-base md:text-lg text-center font-semibold"
                      />
                    </div>
                  </div>
                </div>
              </div>

              <!-- REVIEW MODE: Full payment method cards (when not in entry mode) -->
              <div v-else class="flex flex-col gap-4 md:gap-5">
                <div
                  v-for="(payment, idx) in closingData.payment_reconciliation"
                  :key="idx"
                  :class="[
                    'border rounded-lg p-3 md:p-5 transition-all',
                    payment.difference === 0 ? 'border-success/20 bg-success-soft' :
                    payment.difference > 0 ? 'border-brand/20 bg-brand-soft' :
                    'border-danger/20 bg-danger-soft'
                  ]"
                >
                  <div class="flex items-start justify-between mb-3 md:mb-4 gap-2">
                    <div class="flex items-center gap-2 md:gap-3">
                      <!-- Payment Method Icon -->
                      <div :class="['rounded-lg p-1.5 md:p-2', getPaymentIcon(payment.mode_of_payment).color]">
                        <span class="text-base md:text-xl">{{ getPaymentIcon(payment.mode_of_payment).icon }}</span>
                      </div>
                      <div>
                        <h4 class="text-start text-sm md:text-base font-semibold text-pos-fg">{{ payment.mode_of_payment }}</h4>
                        <TranslatedHTML
                          :tag="'p'"
                          class="text-xs md:text-sm text-pos-muted"
                          :inner="__('Expected: &lt;span class=&quot;font-medium&quot;&gt;{0}&lt;/span&gt;', [formatCurrency(payment.expected_amount)])"
                        />
                      </div>
                    </div>

                    <!-- Status Badge -->
                    <div v-if="payment.closing_amount !== null && payment.closing_amount !== undefined" class="flex-shrink-0">
                      <span v-if="payment.difference === 0" class="inline-flex items-center px-2 md:px-2.5 py-0.5 rounded-full text-xs font-medium bg-success-soft text-success">
                        {{ __('✓ Balanced') }}
                      </span>
                      <span v-else-if="payment.difference > 0" class="inline-flex items-center px-2 md:px-2.5 py-0.5 rounded-full text-xs font-medium bg-brand-soft text-brand-link">
                        {{ __('Over {0}', [formatCurrency(payment.difference)]) }}
                      </span>
                      <span v-else class="inline-flex items-center px-2 md:px-2.5 py-0.5 rounded-full text-xs font-medium bg-danger-soft text-danger">
                        {{ __('Short {0}', [formatCurrency(Math.abs(payment.difference))]) }}
                      </span>
                    </div>
                  </div>

                  <!-- Amount Entry Grid -->
                  <div class="grid grid-cols-1 sm:grid-cols-3 gap-2 md:gap-3">
                    <!-- Opening Amount -->
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-line">
                      <label class="block text-xs font-medium text-pos-muted uppercase mb-0.5 md:mb-1">{{ __('Opening') }}</label>
                      <div class="text-base md:text-lg font-semibold text-pos-fg">
                        {{ formatCurrency(payment.opening_amount) }}
                      </div>
                      <div class="text-xs text-pos-muted mt-0.5 md:mt-1 hidden sm:block">{{ __('Shift start') }}</div>
                    </div>

                    <!-- Expected Amount -->
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-line">
                      <label class="block text-xs font-medium text-pos-muted uppercase mb-0.5 md:mb-1">{{ __('Expected') }}</label>
                      <div class="text-base md:text-lg font-semibold text-pos-fg">
                        {{ formatCurrency(payment.expected_amount) }}
                      </div>
                      <div class="text-xs text-pos-muted mt-0.5 md:mt-1 hidden sm:block">
                        <span v-if="getSalesForPayment(payment) > 0">
                          +{{ formatCurrency(getSalesForPayment(payment)) }}
                        </span>
                        <span v-else>{{ __('No sales') }}</span>
                      </div>
                    </div>

                    <!-- Actual/Closing Amount -->
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-muted/30">
                      <label class="block text-xs font-medium text-pos-fg uppercase mb-0.5 md:mb-1">
                        {{ __('Actual Amount *') }}
                      </label>
                      <Input
                        :modelValue="payment.closing_amount"
                        @update:modelValue="(value) => updateClosingAmount(payment, value)"
                        type="number"
                        step="0.01"
                        min="0"
                        placeholder="0.00"
                        :disabled="showSuccessReport || submitResource.loading"
                        :aria-label="`Enter actual amount for ${payment.mode_of_payment}`"
                        class="text-base md:text-lg"
                      />
                      <div class="text-xs text-pos-muted mt-0.5 md:mt-1 hidden sm:block">
                        {{ showSuccessReport ? __('Final Amount') : __('Count & enter') }}
                      </div>
                    </div>
                  </div>

                  <!-- Difference Alert -->
                  <div v-if="payment.closing_amount !== null && payment.closing_amount !== undefined && payment.difference !== 0"
                       class="text-start mt-2 md:mt-3 p-2 md:p-3 rounded-lg" :class="[
                    payment.difference > 0 ? 'bg-brand-soft border border-brand/20' : 'bg-danger-soft border border-danger/20'
                  ]">
                    <div class="flex items-center justify-between gap-2">
                      <div class="flex-1">
                        <p :class="['text-xs md:text-sm font-medium', payment.difference > 0 ? 'text-brand-link' : 'text-danger']">
                          {{ payment.difference > 0 ? __('Cash Over') : __('Cash Short') }}
                        </p>
                        <p :class="['text-xs', payment.difference > 0 ? 'text-brand-link' : 'text-danger']">
                          {{ payment.difference > 0
                            ? __('You have more than expected.')
                            : __('You have less than expected.')
                          }}
                        </p>
                      </div>
                      <div :class="['text-base md:text-xl font-bold', payment.difference > 0 ? 'text-brand-link' : 'text-danger']">
                        {{ payment.difference > 0 ? '+' : '' }}{{ formatCurrency(payment.difference) }}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Reconciliation Summary (hidden in entry mode when hideExpectedAmount is enabled) -->
            <div v-if="shouldShowSummary" class="text-start bg-pos-bg px-3 py-3 md:px-6 md:py-4 border-t border-pos-line">
              <div class="grid grid-cols-3 gap-2 md:gap-4">
                <div>
                  <p class="text-xs md:text-sm text-pos-muted">{{ __('Total Expected') }}</p>
                  <p class="text-base md:text-xl font-semibold text-pos-fg">{{ formatCurrency(getTotalExpected) }}</p>
                </div>
                <div>
                  <p class="text-xs md:text-sm text-pos-muted">{{ __('Total Actual') }}</p>
                  <p class="text-base md:text-xl font-semibold text-pos-fg">{{ formatCurrency(getTotalActual) }}</p>
                </div>
                <div>
                  <p class="text-xs md:text-sm text-pos-muted">{{ __('Net Variance') }}</p>
                  <p :class="[
                    'text-base md:text-xl font-bold',
                    getTotalDifference === 0 ? 'text-success' :
                    getTotalDifference > 0 ? 'text-brand-link' : 'text-danger'
                  ]">
                    {{ getTotalDifference === 0 ? '✓ ' : getTotalDifference > 0 ? '+' : '' }}{{ formatCurrency(Math.abs(getTotalDifference)) }}
                  </p>
                </div>
              </div>
            </div>
          </div>

          <!-- Currency Reconciliation -->
          <div v-if="closingData.currency_closing_balances && closingData.currency_closing_balances.length > 0" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <div class="px-3 py-3 md:px-6 md:py-4 bg-pos-bg border-b border-pos-line">
              <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
                <div>
                  <h3 class="text-sm md:text-lg font-semibold text-pos-fg">{{ __('Currency Reconciliation') }}</h3>
                  <p class="text-xs md:text-sm text-pos-muted">{{ __('Enter actual amounts for each currency') }}</p>
                </div>
              </div>
            </div>

            <div class="p-3 md:p-6">
              <div class="flex flex-col gap-3 md:gap-4">
                <div
                  v-for="(cb, idx) in closingData.currency_closing_balances"
                  :key="idx"
                  :class="[
                    'border rounded-lg p-3 md:p-4 transition-all',
                    cb.difference === 0 ? 'border-success/20 bg-success-soft' :
                    cb.difference > 0 ? 'border-brand/20 bg-brand-soft' :
                    'border-danger/20 bg-danger-soft'
                  ]"
                >
                  <div class="flex items-start justify-between mb-3 md:mb-4 gap-2">
                    <div>
                      <h4 class="text-start text-sm md:text-base font-semibold text-pos-fg">{{ cb.currency }}</h4>
                      <p class="text-xs text-pos-muted">{{ cb.account }}</p>
                    </div>
                    <div v-if="cb.closing_amount !== null && cb.closing_amount !== undefined" class="flex-shrink-0">
                      <span v-if="cb.difference === 0" class="inline-flex items-center px-2 md:px-2.5 py-0.5 rounded-full text-xs font-medium bg-success-soft text-success">
                        {{ __('✓ Balanced') }}
                      </span>
                      <span v-else-if="cb.difference > 0" class="inline-flex items-center px-2 md:px-2.5 py-0.5 rounded-full text-xs font-medium bg-brand-soft text-brand-link">
                        {{ __('Over {0}', [formatCurrency(cb.difference)]) }}
                      </span>
                      <span v-else class="inline-flex items-center px-2 md:px-2.5 py-0.5 rounded-full text-xs font-medium bg-danger-soft text-danger">
                        {{ __('Short {0}', [formatCurrency(Math.abs(cb.difference))]) }}
                      </span>
                    </div>
                  </div>

                  <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 md:gap-3">
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-line">
                      <label class="block text-xs font-medium text-pos-muted uppercase mb-0.5 md:mb-1">{{ __('Opening') }}</label>
                      <div class="text-sm md:text-base font-semibold text-pos-fg">{{ formatCurrency(cb.opening_amount) }}</div>
                    </div>
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-line">
                      <label class="block text-xs font-medium text-pos-muted uppercase mb-0.5 md:mb-1">{{ __('Net Exchange') }}</label>
                      <div :class="['text-sm md:text-base font-semibold', cb.net_exchange >= 0 ? 'text-success' : 'text-danger']">{{ cb.net_exchange >= 0 ? '+' : '' }}{{ formatCurrency(cb.net_exchange) }}</div>
                    </div>
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-line">
                      <label class="block text-xs font-medium text-pos-muted uppercase mb-0.5 md:mb-1">{{ __('Expected') }}</label>
                      <div class="text-sm md:text-base font-semibold text-pos-fg">{{ formatCurrency(cb.expected_amount) }}</div>
                    </div>
                    <div class="text-start bg-pos-card rounded-lg p-2 md:p-3 border border-pos-muted/30">
                      <label class="block text-xs font-medium text-pos-fg uppercase mb-0.5 md:mb-1">{{ __('Actual *') }}</label>
                      <Input
                        :modelValue="cb.closing_amount"
                        @update:modelValue="(value) => updateCurrencyClosingAmount(cb, value)"
                        type="number"
                        step="0.01"
                        min="0"
                        placeholder="0.00"
                        :disabled="showSuccessReport || submitResource.loading"
                        class="text-sm md:text-base"
                      />
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Currency Exchange Operations -->
          <div v-if="hasCurrencyExchangeOperations" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <div class="px-3 py-3 md:px-6 md:py-4 bg-pos-bg border-b border-pos-line">
              <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
                <div>
                  <h3 class="text-sm md:text-lg font-semibold text-pos-fg">{{ __('عمليات صرف العملات') }}</h3>
                  <p class="text-xs md:text-sm text-pos-muted">{{ __('{0} معاملات', [currencyExchangeCount]) }}</p>
                </div>
              </div>
            </div>

            <div class="overflow-x-auto">
              <table class="min-w-full divide-y divide-pos-line">
                <thead class="bg-pos-bg">
                  <tr>
                    <th scope="col" class="px-3 py-2 text-start text-xs font-medium text-pos-muted uppercase tracking-wider">#</th>
                    <th scope="col" class="px-3 py-2 text-start text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('التاريخ / الوقت') }}</th>
                    <th scope="col" class="px-3 py-2 text-start text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('المصدر') }}</th>
                    <th scope="col" class="px-3 py-2 text-end text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('المبلغ المصدر') }}</th>
                    <th scope="col" class="px-3 py-2 text-start text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('المستهدف') }}</th>
                    <th scope="col" class="px-3 py-2 text-end text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('المبلغ المستهدف') }}</th>
                    <th scope="col" class="px-3 py-2 text-start text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('المرجع') }}</th>
                    <th scope="col" class="px-3 py-2 text-start text-xs font-medium text-pos-muted uppercase tracking-wider">{{ __('الحالة') }}</th>
                  </tr>
                </thead>
                <tbody class="bg-pos-card divide-y divide-pos-line">
                  <tr v-for="(op, idx) in currencyExchangeOperations" :key="idx">
                    <td class="px-3 py-2 whitespace-nowrap text-sm text-pos-muted">{{ idx + 1 }}</td>
                    <td class="px-3 py-2 whitespace-nowrap text-sm text-pos-fg">
                      {{ formatDateTime(op.posting_date + ' ' + op.posting_time) }}
                    </td>
                    <td class="px-3 py-2 whitespace-nowrap text-sm font-medium text-pos-fg">
                      {{ op.source_currency }}
                    </td>
                    <td class="px-3 py-2 whitespace-nowrap text-sm font-semibold text-end"
                      :class="op.transaction_type === 'Sell' ? 'text-warning' : 'text-success'">
                      {{ op.transaction_type === 'Sell' ? '-' : '+' }}{{ formatCurrency(op.source_amount) }}
                    </td>
                    <td class="px-3 py-2 whitespace-nowrap text-sm font-medium text-pos-fg">
                      {{ op.target_currency }}
                    </td>
                    <td class="px-3 py-2 whitespace-nowrap text-sm font-semibold text-end"
                      :class="op.transaction_type === 'Sell' ? 'text-success' : 'text-warning'">
                      {{ op.transaction_type === 'Sell' ? '+' : '-' }}{{ formatCurrency(op.target_amount) }}
                    </td>
                    <td class="px-3 py-2 whitespace-nowrap text-sm text-pos-muted">
                      {{ op.name }}
                    </td>
                    <td class="px-3 py-2 whitespace-nowrap">
                      <span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-success-soft text-success">
                        {{ __(op.status) }}
                      </span>
                    </td>
                  </tr>
                </tbody>
                <tfoot class="bg-pos-bg">
                  <tr>
                    <td class="px-3 py-2 text-sm font-bold text-pos-fg" colspan="3">{{ __('المجاميع') }}</td>
                    <td class="px-3 py-2 text-sm font-bold text-end"
                      :class="totalSourceExchanged >= 0 ? 'text-success' : 'text-warning'">
                      {{ totalSourceExchanged >= 0 ? '+' : '' }}{{ formatCurrency(Math.abs(totalSourceExchanged)) }}
                    </td>
                    <td class="px-3 py-2"></td>
                    <td class="px-3 py-2 text-sm font-bold text-end"
                      :class="totalTargetExchanged >= 0 ? 'text-success' : 'text-warning'">
                      {{ totalTargetExchanged >= 0 ? '+' : '' }}{{ formatCurrency(Math.abs(totalTargetExchanged)) }}
                    </td>
                    <td class="px-3 py-2" colspan="2"></td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>

          <!-- Tax Summary (hidden in entry mode when hideExpectedAmount is enabled) -->
          <div v-if="shouldShowSummary && closingData.taxes && closingData.taxes.length > 0" class="bg-pos-card border border-pos-line rounded-lg overflow-hidden shadow-sm">
            <div class="px-3 py-3 md:px-6 md:py-4 bg-pos-bg border-b border-pos-line">
              <h3 class="text-sm md:text-lg font-medium text-pos-fg">{{ __('Tax Summary') }}</h3>
            </div>
            <div class="p-3 md:p-6">
              <div class="flex flex-col gap-2 md:gap-3">
                <div v-for="(tax, idx) in closingData.taxes" :key="idx" class="flex items-center justify-between py-2 border-b border-pos-line last:border-0">
                  <div>
                    <p class="text-xs md:text-sm font-medium text-pos-fg">{{ tax.account_head }}</p>
                    <p class="text-xs text-pos-muted">{{ formatQuantity(tax.rate) }}%</p>
                  </div>
                  <div class="text-end">
                    <p class="text-sm md:text-base font-semibold text-pos-fg">{{ formatCurrency(tax.amount) }}</p>
                  </div>
                </div>
              </div>
              <div class="mt-3 md:mt-4 pt-3 md:pt-4 border-t border-pos-line">
                <div class="flex items-center justify-between">
                  <span class="text-xs md:text-sm font-medium text-pos-fg">{{ __('Total Tax Collected') }}</span>
                  <span class="text-base md:text-lg font-bold text-pos-fg">{{ formatCurrency(totalTax) }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Error Display -->
          <div v-if="submitResource.error || (errorMessage && !closingDataResource.error)" class="rounded-lg bg-danger-soft border border-danger/20 p-3 md:p-4">
            <div class="flex gap-2 md:gap-3">
              <svg class="h-4 w-4 md:h-5 md:w-5 text-danger flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
              </svg>
              <div class="flex-1">
                <h4 class="text-xs md:text-sm font-medium text-danger">{{ __('Error Closing Shift') }}</h4>
                <p class="text-xs md:text-sm text-danger mt-1">{{ errorMessage || submitResource.error }}</p>
                <button
                  v-if="errorMessage"
                  @click="errorMessage = ''"
                  class="mt-2 text-xs text-danger hover:text-danger underline"
                >
                  {{ __('Dismiss') }}
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Error State -->
        <div v-else-if="closingDataResource.error || errorMessage" class="rounded-lg bg-danger-soft border border-danger/20 p-3 md:p-4">
          <div class="flex gap-2 md:gap-3">
            <svg class="h-4 w-4 md:h-5 md:w-5 text-danger flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
            </svg>
            <div>
              <h3 class="text-xs md:text-sm font-medium text-danger">{{ __('Failed to Load Shift Data') }}</h3>
              <p class="text-xs md:text-sm text-danger mt-1">{{ errorMessage || closingDataResource.error }}</p>
            </div>
          </div>
        </div>
      </div>
    </template>

    <template #actions>
      <div class="flex flex-col sm:flex-row justify-between w-full items-stretch sm:items-center gap-2 sm:gap-0">
        <!-- Left side - Cancel/Close button -->
        <Button
          variant="subtle"
          @click="closeDialog"
          :disabled="submitResource.loading"
          class="order-2 sm:order-1"
        >
          {{ showSuccessReport ? __('Close') : __('Cancel') }}
        </Button>

        <div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 sm:gap-3 order-1 sm:order-2">
          <!-- Validation Warning (only in entry mode) -->
          <div v-if="!canSubmit && closingData && !showSuccessReport" class="text-xs md:text-sm text-warning font-medium text-center sm:text-end">
            {{ __('Please enter all closing amounts') }}
          </div>

          <!-- Success message (shown in report view) -->
          <div v-if="showSuccessReport" class="text-xs md:text-sm text-success font-medium text-center sm:text-end">
            {{ __('✓ Shift closed successfully') }}
          </div>

          <!-- Submit/Close button (only shown in entry mode) -->
          <Button
            v-if="!showSuccessReport"
            variant="solid"
            theme="blue"
            @click="requestCloseConfirm"
            :loading="submitResource.loading"
            :disabled="!canSubmit"
          >
            {{ submitResource.loading ? __('Closing Shift...') : __('Close Shift') }}
          </Button>
        </div>
      </div>
    </template>
  </Dialog>

  <!-- Confirmation before closing the shift -->
  <Dialog v-model="showCloseConfirm" :options="{ title: __('Confirm Shift Closing'), size: 'sm' }">
    <template #body-content>
      <p class="text-sm text-pos-fg">
        {{ __('Are you sure you want to close the shift? This action cannot be undone, and you will not be able to make sales until a new shift is opened.') }}
      </p>
    </template>
    <template #actions>
      <div class="flex justify-end gap-2 w-full">
        <Button variant="subtle" @click="showCloseConfirm = false">
          {{ __('Cancel') }}
        </Button>
        <Button variant="solid" theme="red" @click="confirmCloseShift">
          {{ __('Yes, Close Shift') }}
        </Button>
      </div>
    </template>
  </Dialog>
</template>

<script setup>
import { Button, Dialog, Input } from "frappe-ui"
import { computed, reactive, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useShift } from "../composables/useShift"
import { useFormatters } from "../composables/useFormatters"
import { usePOSSettingsStore } from "../stores/posSettings"
import { useToast } from "../composables/useToast"
import { isOffline } from "../utils/offline"
import { offlineWorker } from "../utils/offline/workerClient"
import TranslatedHTML from "./common/TranslatedHTML.vue"

const props = defineProps({
	modelValue: {
		type: Boolean,
		required: true,
	},
	openingShift: {
		type: String,
		required: true,
		validator: (value) => value && value.length > 0,
	},
})

const emit = defineEmits(["update:modelValue", "shift-closed", "after-leave"])

const open = computed({
	get: () => props.modelValue,
	set: (value) => emit("update:modelValue", value),
})

const { getClosingShiftData, submitClosingShift } = useShift()
const { formatCurrency, formatQuantity, formatDateTime, formatTime, formatDate } = useFormatters()
const posSettingsStore = usePOSSettingsStore()
const { hideExpectedAmount } = storeToRefs(posSettingsStore)

const closingData = ref(null)
const closingDataResource = getClosingShiftData
const submitResource = submitClosingShift
const showInvoiceDetails = ref(false)
const showCustomerPayments = ref(false) // Track if customer payments section is expanded
const showSupplierPayments = ref(false) // Track if supplier payments section is expanded
const showShiftExpenses = ref(false) // Track if shift expenses section is expanded
const showSuccessReport = ref(false) // Track if shift is closed and showing report
const errorMessage = ref('') // User-friendly error message
const invoiceDisplayLimit = ref(10)
const invoiceDisplayOptions = [10, 20, 50, 100, 'all']

const { showError } = useToast()

/**
 * The shift can't be closed while offline or while invoices made offline are
 * still waiting to sync, otherwise they would miss this shift's closing.
 * Returns the reason message, or null when closing is allowed.
 */
async function getCloseBlockReason() {
	if (isOffline()) {
		return __("Cannot close the shift while offline. Please reconnect to the internet first.")
	}
	let pending = 0
	try {
		pending = await offlineWorker.getOfflineInvoiceCount()
	} catch (error) {
		console.error("Failed to get pending offline invoice count:", error)
	}
	if (pending > 0) {
		return __("Cannot close the shift: {0} offline invoice(s) are not synced yet. Please sync them first.", [pending])
	}
	return null
}

// Watch dialog open state
watch(open, async (isOpen) => {
	if (isOpen && props.openingShift) {
		const blockReason = await getCloseBlockReason()
		if (blockReason) {
			showError(blockReason)
			open.value = false
			return
		}
		// Refresh POS settings to get latest hideExpectedAmount value
		await posSettingsStore.reloadSettings()
		loadClosingData()
	}
})

async function loadClosingData() {
	try {
		errorMessage.value = '' // Clear any previous errors

		const data = await closingDataResource.submit({
			opening_shift: props.openingShift,
		})

		// Make payment_reconciliation reactive
		if (data.payment_reconciliation) {
			data.payment_reconciliation = data.payment_reconciliation.map((payment) => {
				// Default closing_amount to expected_amount if not set or is 0/empty
				const hasClosingAmount = payment.closing_amount !== null && 
				                         payment.closing_amount !== undefined && 
				                         payment.closing_amount !== "" &&
				                         Number.parseFloat(payment.closing_amount) > 0
				const defaultClosingAmount = hasClosingAmount 
					? payment.closing_amount 
					: (payment.expected_amount ?? 0)
				
				return reactive({
					...payment,
					closing_amount: defaultClosingAmount,
					difference: 0,
				})
			})

			// Calculate initial differences
			data.payment_reconciliation.forEach((payment) => {
				calculateDifference(payment)
			})
		}

		// Make currency_closing_balances reactive
		if (data.currency_closing_balances) {
			data.currency_closing_balances = data.currency_closing_balances.map((cb) => {
				const hasClosing = cb.closing_amount !== null && cb.closing_amount !== undefined && cb.closing_amount !== '' && Number.parseFloat(cb.closing_amount) > 0
				const defaultClosing = hasClosing ? cb.closing_amount : (cb.expected_amount ?? 0)
				return reactive({
					...cb,
					closing_amount: defaultClosing,
					difference: 0,
				})
			})
			data.currency_closing_balances.forEach((cb) => {
				calculateCurrencyDifference(cb)
			})
		}

		closingData.value = data

		// Auto-expand invoice details if there are few invoices
		if (invoiceCount.value > 0 && invoiceCount.value <= 10) {
			showInvoiceDetails.value = true
		}
	} catch (error) {
		console.error("Error loading closing data:", error)
		errorMessage.value = __('Unable to load shift data. Please check your connection and try again.')
	}
}

function calculateDifference(payment) {
	const closing = Number.parseFloat(payment.closing_amount) || 0
	const expected = Number.parseFloat(payment.expected_amount) || 0
	payment.difference = closing - expected
}

function calculateCurrencyDifference(cb) {
	const closing = Number.parseFloat(cb.closing_amount) || 0
	const expected = Number.parseFloat(cb.expected_amount) || 0
	cb.difference = closing - expected
	cb.net_exchange = (Number.parseFloat(cb.receipts) || 0) - (Number.parseFloat(cb.payments) || 0)
}

// New function to handle closing amount updates with proper reactivity
function updateClosingAmount(payment, value) {
	payment.closing_amount = value
	calculateDifference(payment)
}

function updateCurrencyClosingAmount(cb, value) {
	cb.closing_amount = value
	calculateCurrencyDifference(cb)
}

const canSubmit = computed(() => {
	if (!closingData.value || !closingData.value.payment_reconciliation)
		return false

	// Check if all payment closing amounts are filled
	const paymentsOk = closingData.value.payment_reconciliation.every(
		(payment) =>
			payment.closing_amount !== null &&
			payment.closing_amount !== undefined &&
			payment.closing_amount !== "",
	)

	// Check if all currency closing amounts are filled (if present)
	const currencies = closingData.value.currency_closing_balances || []
	const currenciesOk = currencies.every(
		(cb) =>
			cb.closing_amount !== null &&
			cb.closing_amount !== undefined &&
			cb.closing_amount !== "",
	)

	return paymentsOk && currenciesOk
})

const showCloseConfirm = ref(false)

function requestCloseConfirm() {
	if (!closingData.value || !canSubmit.value || submitResource.loading) return
	showCloseConfirm.value = true
}

function confirmCloseShift() {
	showCloseConfirm.value = false
	submitClosing()
}

async function submitClosing() {
	if (!closingData.value) return

	try {
		errorMessage.value = '' // Clear any previous errors

		// Ensure all differences are calculated
		if (closingData.value.payment_reconciliation) {
			closingData.value.payment_reconciliation.forEach((payment) => {
				calculateDifference(payment)
			})
		}
		if (closingData.value.currency_closing_balances) {
			closingData.value.currency_closing_balances.forEach((cb) => {
				calculateCurrencyDifference(cb)
			})
		}

		// Re-check: connection may have dropped or invoices queued since opening
		const blockReason = await getCloseBlockReason()
		if (blockReason) {
			errorMessage.value = blockReason
			return
		}

		// Submit to server
		await submitResource.submit({ closing_shift: closingData.value })

		// If hideExpectedAmount is enabled, show success report before closing
		if (hideExpectedAmount.value) {
			showSuccessReport.value = true
			// Auto-expand invoice details in success report
			if (invoiceCount.value > 0 && invoiceCount.value <= 10) {
				showInvoiceDetails.value = true
			}
		} else {
			// Normal mode: close immediately
			emit("shift-closed")
			closeDialog()
		}
	} catch (error) {
		console.error("Error submitting closing shift:", error)
		errorMessage.value = __('Failed to close shift. Please verify all amounts and try again.')
	}
}

function closeDialog() {
	// Emit shift-closed event if we're closing from success report
	if (showSuccessReport.value) {
		emit("shift-closed")
	}

	open.value = false
	closingData.value = null
	showInvoiceDetails.value = false
	showSuccessReport.value = false // Reset report view
	errorMessage.value = '' // Clear error messages
}

// UI State Computed Properties
const shouldShowSummary = computed(() =>
	!hideExpectedAmount.value || showSuccessReport.value
)

const isInEntryMode = computed(() =>
	hideExpectedAmount.value && !showSuccessReport.value
)

const reconciliationMessage = computed(() => {
	if (isInEntryMode.value) {
		return 'Enter the actual counted amounts for each payment method'
	}
	if (showSuccessReport.value && hideExpectedAmount.value) {
		return 'Shift closed successfully - Review the final reconciliation below'
	}
	return 'Count your cash and enter actual amounts below'
})

// Computed properties for real-time recalculation
const invoiceCount = computed(() => {
	if (!closingData.value) return 0
	const transactions = closingData.value.pos_transactions || []
	return transactions.length
})

const displayedInvoices = computed(() => {
	if (!closingData.value) return []
	const transactions = closingData.value.pos_transactions || []
	if (invoiceDisplayLimit.value === 'all') return transactions
	return transactions.slice(0, Number(invoiceDisplayLimit.value))
})

// Check if there are any return invoices
const hasReturns = computed(() => {
	if (!closingData.value) return false
	return (closingData.value.returns_count || 0) > 0
})

// Shift notes
const shiftNotesCount = computed(() => {
	if (!closingData.value) return 0
	return (closingData.value.shift_notes || []).length
})

const hasShiftNotes = computed(() => shiftNotesCount.value > 0)

// Split payments into customer (Receive) and supplier (Pay)
const customerPayments = computed(() => {
	if (!closingData.value) return []
	const payments = closingData.value.pos_payments || []
	return payments.filter(p => (p.party_type || 'Customer') === 'Customer')
})

const supplierPayments = computed(() => {
	if (!closingData.value) return []
	const payments = closingData.value.pos_payments || []
	return payments.filter(p => p.party_type === 'Supplier')
})

const hasCustomerPayments = computed(() => customerPayments.value.length > 0)
const hasSupplierPayments = computed(() => supplierPayments.value.length > 0)

const customerPaymentsCount = computed(() => customerPayments.value.length)
const supplierPaymentsCount = computed(() => supplierPayments.value.length)

const totalCustomerPayments = computed(() => {
	return customerPayments.value.reduce(
		(sum, payment) => sum + Number.parseFloat(payment.paid_amount || 0),
		0,
	)
})

const totalSupplierPayments = computed(() => {
	return supplierPayments.value.reduce(
		(sum, payment) => sum + Number.parseFloat(payment.paid_amount || 0),
		0,
	)
})

// Shift expenses
const shiftExpenses = computed(() => {
	if (!closingData.value) return []
	return closingData.value.shift_expenses || []
})

const hasShiftExpenses = computed(() => shiftExpenses.value.length > 0)
const shiftExpensesCount = computed(() => shiftExpenses.value.length)

const totalShiftExpenses = computed(() => {
	return shiftExpenses.value.reduce(
		(sum, expense) => sum + Number.parseFloat(expense.amount || 0),
		0,
	)
})

// Count of sales invoices (non-returns)
const salesInvoiceCount = computed(() => {
	if (!closingData.value) return 0
	const transactions = closingData.value.pos_transactions || []
	return transactions.filter(t => !t.is_return).length
})

const totalTax = computed(() => {
	if (!closingData.value || !closingData.value.taxes) return 0
	return closingData.value.taxes.reduce(
		(sum, tax) => sum + Number.parseFloat(tax.amount || 0),
		0,
	)
})

const totalCashSales = computed(() => {
	if (!closingData.value) return 0
	return closingData.value.cash_sales_total ?? 0
})

const grossSales = computed(() => {
	if (!closingData.value) return 0
	return closingData.value.sales_total ?? closingData.value.grand_total ?? 0
})
const getTotalExpected = computed(() => {
	if (!closingData.value || !closingData.value.payment_reconciliation) return 0
	return closingData.value.payment_reconciliation.reduce(
		(sum, payment) => sum + Number.parseFloat(payment.expected_amount || 0),
		0,
	)
})

const getTotalActual = computed(() => {
	if (!closingData.value || !closingData.value.payment_reconciliation) return 0
	return closingData.value.payment_reconciliation.reduce(
		(sum, payment) => sum + Number.parseFloat(payment.closing_amount || 0),
		0,
	)
})

const getTotalDifference = computed(() => {
	return getTotalActual.value - getTotalExpected.value
})

// Currency Exchange Operations
const currencyExchangeOperations = computed(() => {
	if (!closingData.value) return []
	return closingData.value.currency_exchange_operations || []
})

const hasCurrencyExchangeOperations = computed(() => currencyExchangeOperations.value.length > 0)

const currencyExchangeCount = computed(() => currencyExchangeOperations.value.length)

const totalSourceExchanged = computed(() => {
	return currencyExchangeOperations.value.reduce((sum, op) => {
		const amt = Number.parseFloat(op.source_amount || 0)
		return op.transaction_type === 'Sell' ? sum - amt : sum + amt
	}, 0)
})

const totalTargetExchanged = computed(() => {
	return currencyExchangeOperations.value.reduce((sum, op) => {
		const amt = Number.parseFloat(op.target_amount || 0)
		return op.transaction_type === 'Sell' ? sum + amt : sum - amt
	}, 0)
})

function getSalesForPayment(payment) {
	return (
		Number.parseFloat(payment.expected_amount || 0) -
		Number.parseFloat(payment.opening_amount || 0)
	)
}

function getShiftDuration() {
	if (!closingData.value || !closingData.value.period_start_date) return __("N/A")

	const start = new Date(closingData.value.period_start_date)
	const end = new Date()
	const diff = end - start

	const hours = Math.floor(diff / (1000 * 60 * 60))
	const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))

	if (hours > 0) {
    return __('{0}h {1}m', [hours, minutes])
	}
	return __('{0}m', [minutes])
}

function getTransactionDateTime(row) {
	if (row?.transaction_datetime) return row.transaction_datetime
	const posting_date = row?.posting_date
	const posting_time = row?.posting_time
	if (posting_date && posting_time) return `${posting_date} ${posting_time}`
	return row?.creation || posting_date || ""
}

function getPaymentIcon(method) {
	const methodLower = method.toLowerCase()

	if (methodLower.includes("cash")) {
		return { icon: "💵", color: "bg-success" }
	} else if (
		methodLower.includes("card") ||
		methodLower.includes("credit") ||
		methodLower.includes("debit")
	) {
		return { icon: "💳", color: "bg-brand" }
	} else if (
		methodLower.includes("mobile") ||
		methodLower.includes("wallet") ||
		methodLower.includes("upi") ||
		methodLower.includes("phone")
	) {
		return { icon: "📱", color: "bg-brand" }
	} else if (methodLower.includes("bank") || methodLower.includes("transfer")) {
		return { icon: "🏦", color: "bg-brand" }
	} else if (methodLower.includes("cheque") || methodLower.includes("check")) {
		return { icon: "📝", color: "bg-warning" }
	} else {
		return { icon: "💰", color: "bg-pos-muted" }
	}
}
</script>
