<template>
	<div class="flex items-center gap-2 px-3 py-1.5 rounded-control border" :class="badgeClasses">
		<svg v-if="icon" class="w-4 h-4" :class="iconClasses" :fill="iconFill" stroke="currentColor" viewBox="0 0 24 24">
			<path :stroke-linecap="strokeLinecap" :stroke-linejoin="strokeLinejoin" :stroke-width="strokeWidth" :d="icon"/>
		</svg>
		<div v-if="label || value" :class="textSize">
			<span v-if="label" class="text-pos-muted">{{ label }}</span>
			<span v-if="value" class="font-semibold text-pos-fg" :class="{ 'ms-1': label }">{{ value }}</span>
		</div>
		<span v-else class="font-semibold text-pos-fg" :class="textSize">{{ text }}</span>
	</div>
</template>

<script setup>
import { computed } from "vue"

const props = defineProps({
	variant: {
		type: String,
		default: "blue", // blue, green, orange, red, gray
		validator: (value) =>
			["blue", "green", "orange", "red", "gray"].includes(value),
	},
	icon: {
		type: String,
		default: null,
	},
	iconFill: {
		type: String,
		default: "none",
	},
	strokeLinecap: {
		type: String,
		default: "round",
	},
	strokeLinejoin: {
		type: String,
		default: "round",
	},
	strokeWidth: {
		type: String,
		default: "2",
	},
	text: {
		type: String,
		default: "",
	},
	label: {
		type: String,
		default: null,
	},
	value: {
		type: String,
		default: null,
	},
	size: {
		type: String,
		default: "sm", // xs, sm, md
		validator: (value) => ["xs", "sm", "md"].includes(value),
	},
})

const badgeClasses = computed(() => {
	const variants = {
		// Variant names kept for compatibility; mapped to Baron tokens.
		blue: "bg-brand-soft border-brand/15",
		green: "bg-success-soft border-success/20",
		orange: "bg-warning-soft border-warning/20",
		red: "bg-danger-soft border-danger/20",
		gray: "bg-pos-bg border-pos-line",
	}
	return variants[props.variant] || variants.blue
})

const iconClasses = computed(() => {
	const variants = {
		blue: "text-brand-link",
		green: "text-success",
		orange: "text-warning",
		red: "text-danger",
		gray: "text-pos-muted",
	}
	return variants[props.variant] || variants.blue
})

const textSize = computed(() => {
	const sizes = {
		xs: "text-xs",
		sm: "text-sm",
		md: "text-base",
	}
	return sizes[props.size] || sizes.sm
})
</script>
