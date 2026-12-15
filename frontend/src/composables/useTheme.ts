import { ref, watch } from "vue";

const STORAGE_KEY = "mail_platform_theme";

function preferredDark(): boolean {
  const saved = localStorage.getItem(STORAGE_KEY);
  if (saved) return saved === "dark";
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

const isDark = ref(preferredDark());

function apply() {
  document.documentElement.classList.toggle("dark", isDark.value);
}

watch(isDark, () => {
  apply();
  localStorage.setItem(STORAGE_KEY, isDark.value ? "dark" : "light");
});

apply();

export function useTheme() {
  function toggle() {
    isDark.value = !isDark.value;
  }
  function setDark(value: boolean) {
    isDark.value = value;
  }
  return { isDark, toggle, setDark };
}
