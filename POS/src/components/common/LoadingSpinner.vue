<template>
	<div class="flex-1 flex items-center justify-center bg-pos-bg">
		<div class="text-center">
			<BaronLogo mode="loop" class="w-24 h-24 mx-auto" />
			<p v-if="text" class="mt-4 text-sm text-pos-muted">{{ text }}</p>
		</div>
	</div>
</template>

<script setup>
import BaronLogo from "@/components/common/BaronLogo.vue"

defineProps({
	text: {
		type: String,
		default: __("Loading..."),
	},
})
</script>
