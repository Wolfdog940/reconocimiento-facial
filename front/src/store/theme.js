import { create } from "zustand";
export function currentTheme() {
  return (
    localStorage.getItem("iris-theme") ||
    (window.matchMedia?.("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light")
  );
}
export const useThemeStore = create(() => ({ mode: currentTheme() }));
export function applyTheme(mode) {
  document.documentElement.dataset.theme = mode;
  localStorage.setItem("iris-theme", mode);
  useThemeStore.setState({ mode });
}
