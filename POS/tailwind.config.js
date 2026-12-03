import frappeUIPreset from "frappe-ui/tailwind"

// Colors read the RGB-channel CSS variables defined in src/index.css,
// so light / Baron Night switch automatically and opacity modifiers work.
const token = (name) => `rgb(var(--${name}) / <alpha-value>)`

export default {
	presets: [frappeUIPreset],
	content: [
		"./index.html",
		"./src/**/*.{vue,js,ts,jsx,tsx}",
		"./node_modules/frappe-ui/src/components/**/*.{vue,js,ts,jsx,tsx}",
	],
	theme: {
		extend: {
			// Names avoid frappe-ui's own semantic keys (surface, ink, outline).
			colors: {
				brand: {
					DEFAULT: token("brand"),
					hover: token("brand-hover"),
					soft: token("brand-soft"),
					fg: token("brand-fg"),
					link: token("brand-link"),
				},
				gold: {
					DEFAULT: token("gold"),
					soft: token("gold-soft"),
					fg: token("gold-fg"),
				},
				pos: {
					bg: token("pos-bg"),
					card: token("pos-card"),
					line: token("pos-line"),
					fg: token("pos-fg"),
					muted: token("pos-muted"),
					sidebar: token("pos-sidebar"),
					"sidebar-fg": token("pos-sidebar-fg"),
				},
				success: { DEFAULT: token("success"), soft: token("success-soft") },
				danger: { DEFAULT: token("danger"), soft: token("danger-soft") },
				warning: { DEFAULT: token("warning"), soft: token("warning-soft") },
			},
			fontFamily: {
				sans: [
					"SaudiRiyalSymbol",
					"IBM Plex Sans Arabic",
					"Inter",
					"sans-serif",
				],
			},
			// frappe-ui bakes weight 400/420 and positive letter-spacing into
			// every text size. With IBM Plex Sans Arabic that reads too thin and
			// spreads Arabic letters, so sizes carry weight 500 and no tracking.
			fontSize: Object.fromEntries(
				[
					["2xs", "11px", "1.15"], ["xs", "12px", "1.15"], ["sm", "13px", "1.15"],
					["base", "14px", "1.15"], ["lg", "16px", "1.15"], ["xl", "18px", "1.15"],
					["2xl", "20px", "1.15"], ["3xl", "24px", "1.15"],
					["p-2xs", "11px", "1.6"], ["p-xs", "12px", "1.6"], ["p-sm", "13px", "1.5"],
					["p-base", "14px", "1.5"], ["p-lg", "16px", "1.5"], ["p-xl", "18px", "1.42"],
					["p-2xl", "20px", "1.38"], ["p-3xl", "24px", "1.2"],
				].map(([k, size, lh]) => [k, [size, { lineHeight: lh, letterSpacing: "0", fontWeight: "500" }]]),
			),
			// One step heavier across the board (font ships 400–700)
			fontWeight: {
				normal: "500",
				medium: "600",
				semibold: "600",
				bold: "700",
				extrabold: "700",
				black: "700",
			},
			borderRadius: {
				card: "var(--pos-radius-card)",
				control: "var(--pos-radius-control)",
			},
		},
	},
	plugins: [],
}
