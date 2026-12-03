<template>
	<!-- Baron Systems mark. mode: "loop" (draw → fill → fade, forever),
	     "once" (draws in, then stays filled) or "static" (filled, no motion). -->
	<div :class="['baron-logo', `baron-logo--${mode}`, { 'baron-logo--glow': glow }]">
		<svg viewBox="50 20 760 760" role="img" aria-label="Baron Systems">
			<defs>
				<linearGradient :id="ids.left" x1="0" y1="1" x2="1" y2="0">
					<stop offset="0" stop-color="#2a6fc9" />
					<stop offset="1" stop-color="#4f9be0" />
				</linearGradient>
				<linearGradient :id="ids.right" x1="0" y1="0" x2="1" y2="1">
					<stop offset="0" stop-color="#4aa6e8" />
					<stop offset="1" stop-color="#7cc8f5" />
				</linearGradient>
				<!-- Circuit traces cut out of the left leg -->
				<mask :id="ids.traces" maskUnits="userSpaceOnUse" x="0" y="0" width="860" height="800">
					<rect x="0" y="0" width="860" height="800" fill="#fff" />
					<g fill="none" stroke="#000" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">
						<path d="M150 381 H440" />
						<path d="M300 381 Q316 381 324 367 L370 278" />
						<path d="M150 432 H254 Q268 432 282 422 Q296 412 314 412 H440" />
						<path d="M120 494 H224 Q238 494 252 484 L280 470" />
						<path d="M222 560 L165 668" />
					</g>
					<g fill="#000">
						<circle cx="381" cy="256" r="27" />
						<circle cx="304" cy="470" r="25" />
						<circle cx="229" cy="537" r="25" />
					</g>
				</mask>
			</defs>
			<g class="fill" stroke-linejoin="round">
				<path
					d="M432 66 L500 180 L246 664 L86 671 Z"
					:fill="`url(#${ids.left})`"
					:stroke="`url(#${ids.left})`"
					stroke-width="14"
					:mask="`url(#${ids.traces})`"
				/>
				<path
					d="M517 214 L779 666 L607 666 L438 372 Z"
					:fill="`url(#${ids.right})`"
					:stroke="`url(#${ids.right})`"
					stroke-width="16"
				/>
				<path d="M350 529 L486 529 L292 648 Z" fill="#3f8fe0" stroke="#3f8fe0" stroke-width="10" />
			</g>
			<template v-if="mode !== 'static'">
				<path class="stroke" pathLength="1" d="M432 66 L500 180 L246 664 L86 671 Z" />
				<path class="stroke two" pathLength="1" d="M517 214 L779 666 L607 666 L438 372 Z" />
				<path class="stroke three" pathLength="1" d="M350 529 L486 529 L292 648 Z" />
			</template>
		</svg>
	</div>
</template>

<script>
// SVG ids are document-global: each instance gets its own so several logos
// (header + loading screen) never share gradients or masks.
let instanceCount = 0
</script>

<script setup>
defineProps({
	mode: {
		type: String,
		default: "loop",
		validator: (v) => ["loop", "once", "static"].includes(v),
	},
	glow: { type: Boolean, default: true },
})

instanceCount += 1
const ids = {
	left: `bm-left-${instanceCount}`,
	right: `bm-right-${instanceCount}`,
	traces: `bm-traces-${instanceCount}`,
}
</script>

<style scoped>
.baron-logo svg {
	display: block;
	width: 100%;
	height: 100%;
	overflow: visible;
}
.baron-logo--glow {
	filter: drop-shadow(0 0 18px rgba(95, 168, 240, 0.35));
}

.stroke {
	fill: none;
	stroke: #9fd8ff;
	stroke-width: 7;
	stroke-linejoin: round;
	stroke-dasharray: 1;
	stroke-dashoffset: 1;
}

/* loop: full 3.6s cycle, forever (from the brand animation spec) */
.baron-logo--loop .stroke {
	animation: baron-draw 3.6s ease-in-out infinite;
}
.baron-logo--loop .stroke.two {
	animation-delay: 0.25s;
}
.baron-logo--loop .stroke.three {
	animation-delay: 0.5s;
}
.baron-logo--loop .fill {
	opacity: 0;
	animation: baron-fill 3.6s ease-in-out 0.25s infinite;
}

/* once: same draw-in, then the mark stays filled */
.baron-logo--once .stroke {
	animation: baron-draw-once 2.4s ease-in-out forwards;
}
.baron-logo--once .stroke.two {
	animation-delay: 0.25s;
}
.baron-logo--once .stroke.three {
	animation-delay: 0.5s;
}
.baron-logo--once .fill {
	opacity: 0;
	animation: baron-fill-once 2.4s ease-in-out 0.25s forwards;
}

@keyframes baron-draw {
	0% { stroke-dashoffset: 1; opacity: 1; }
	30% { stroke-dashoffset: 0; }
	78% { stroke-dashoffset: 0; opacity: 1; }
	92%, 100% { stroke-dashoffset: 0; opacity: 0; }
}
@keyframes baron-fill {
	0%, 22% { opacity: 0; }
	38%, 76% { opacity: 1; }
	90%, 100% { opacity: 0; }
}
@keyframes baron-draw-once {
	0% { stroke-dashoffset: 1; opacity: 1; }
	45% { stroke-dashoffset: 0; opacity: 1; }
	100% { stroke-dashoffset: 0; opacity: 0; }
}
@keyframes baron-fill-once {
	0%, 30% { opacity: 0; }
	60%, 100% { opacity: 1; }
}

@media (prefers-reduced-motion: reduce) {
	.stroke {
		display: none;
	}
	.fill {
		animation: none !important;
		opacity: 1 !important;
	}
}
</style>
