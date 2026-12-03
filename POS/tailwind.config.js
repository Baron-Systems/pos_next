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
			borderRadius: {
				card: "var(--pos-radius-card)",
				control: "var(--pos-radius-control)",
			},
		},
	},
	plugins: [],
}
