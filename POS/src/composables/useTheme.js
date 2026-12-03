/**
 * Light / Baron Night theme switch.
 *
 * The theme is a `data-theme` attribute on <html>: "dark" turns on the
 * Baron Night tokens in src/index.css and frappe-ui's own dark styles.
 * The choice is kept per device in localStorage. index.html applies it
 * before the app loads so the page does not flash light first.
 */
import { computed, ref } from "vue"

const STORAGE_KEY = "pos_theme"
const THEME_COLORS = { light: "#1E2A5A", dark: "#0C1020" }

function readStored() {
	try {
		return localStorage.getItem(STORAGE_KEY) === "dark" ? "dark" : "light"
	} catch {
		return "light"
	}
}

const theme = ref(readStored())

function apply(value) {
	const root = document.documentElement
	if (value === "dark") root.setAttribute("data-theme", "dark")
	else root.removeAttribute("data-theme")
	document
		.querySelector('meta[name="theme-color"]')
		?.setAttribute("content", THEME_COLORS[value])
}

apply(theme.value)

export function useTheme() {
	const isDark = computed(() => theme.value === "dark")

	function setTheme(value) {
		theme.value = value === "dark" ? "dark" : "light"
		try {
			localStorage.setItem(STORAGE_KEY, theme.value)
		} catch {
			// storage unavailable (private mode): theme still applies for this session
		}
		apply(theme.value)
	}

	function toggleTheme() {
		setTheme(isDark.value ? "light" : "dark")
	}

	return { theme, isDark, setTheme, toggleTheme }
}
