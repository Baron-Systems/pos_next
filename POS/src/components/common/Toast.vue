<template>
	<Teleport to="body">
		<Transition :name="isRTL ? 'toast-slide-rtl' : 'toast-slide-ltr'">
			<div
				v-if="showToast && toastNotification"
				class="fixed top-4 end-4 z-[9999] max-w-md"
			>
				<div
					:class="[
						'rounded-lg shadow-xl p-4 flex items-start gap-3',
						toastNotification.type === 'success' ? 'bg-success-soft border-s-4 border-success' : '',
						toastNotification.type === 'error' ? 'bg-danger-soft border-s-4 border-danger' : '',
						toastNotification.type === 'warning' ? 'bg-warning-soft border-s-4 border-warning' : ''
					]"
				>
					<div class="flex-shrink-0">
						<FeatherIcon
							:name="toastNotification.type === 'success' ? 'check-circle' : toastNotification.type === 'error' ? 'x-circle' : 'alert-circle'"
							:class="[
								'w-5 h-5',
								toastNotification.type === 'success' ? 'text-success' : '',
								toastNotification.type === 'error' ? 'text-danger' : '',
								toastNotification.type === 'warning' ? 'text-warning' : ''
							]"
						/>
					</div>
					<div class="flex-1 min-w-0">
						<p
							:class="[
								'text-sm font-semibold',
								toastNotification.type === 'success' ? 'text-success' : '',
								toastNotification.type === 'error' ? 'text-danger' : '',
								toastNotification.type === 'warning' ? 'text-warning' : ''
							]"
						>
							{{ toastNotification.title }}
						</p>
						<p
							:class="[
								'text-sm mt-1',
								toastNotification.type === 'success' ? 'text-success' : '',
								toastNotification.type === 'error' ? 'text-danger' : '',
								toastNotification.type === 'warning' ? 'text-warning' : ''
							]"
						>
							{{ toastNotification.message }}
						</p>
					</div>
					<button
						@click="hideToast"
						class="flex-shrink-0"
					>
						<FeatherIcon
							name="x"
							:class="[
								'w-4 h-4',
								toastNotification.type === 'success' ? 'text-success hover:text-success' : '',
								toastNotification.type === 'error' ? 'text-danger hover:text-danger' : '',
								toastNotification.type === 'warning' ? 'text-warning hover:text-warning' : ''
							]"
						/>
					</button>
				</div>
			</div>
		</Transition>
	</Teleport>
</template>

<script setup>
import { useToast } from "@/composables/useToast"
import { useLocale } from "@/composables/useLocale"
import { FeatherIcon } from "frappe-ui"

const { toastNotification, showToast, hideToast } = useToast()
const { isRTL } = useLocale()
</script>

<style scoped>
/* Common transition timing */
.toast-slide-ltr-enter-active,
.toast-slide-ltr-leave-active,
.toast-slide-rtl-enter-active,
.toast-slide-rtl-leave-active {
	transition: all 0.3s ease;
}

/* LTR: slide from right (end side) */
.toast-slide-ltr-enter-from,
.toast-slide-ltr-leave-to {
	opacity: 0;
	transform: translateX(100%);
}

/* RTL: slide from left (end side in RTL) */
.toast-slide-rtl-enter-from,
.toast-slide-rtl-leave-to {
	opacity: 0;
	transform: translateX(-100%);
}
</style>
