(() => {
    "use strict";
    const key = "ymd.theme";
    const preference = window.matchMedia("(prefers-color-scheme: dark)");
    let override;
    try { override = localStorage.getItem(key); } catch (_error) { /* Storage can be blocked. */ }

    function apply() {
        const theme = override === "light" || override === "dark"
            ? override : preference.matches ? "dark" : "light";
        document.documentElement.dataset.theme = theme;
        document.querySelector('meta[name="theme-color"]')?.setAttribute("content", theme === "dark" ? "#141416" : "#f7f7f8");
        const button = document.querySelector("[data-workspace-theme]");
        if (button) {
            const name = theme === "dark" ? "oscuro" : "claro";
            button.textContent = `Tema ${name}`;
            button.setAttribute("aria-label", `Tema ${name}. Cambiar tema`);
        }
    }

    apply();
    preference.addEventListener("change", apply);
    document.addEventListener("DOMContentLoaded", () => {
        apply();
        document.querySelector("[data-workspace-theme]")?.addEventListener("click", () => {
            override = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
            try { localStorage.setItem(key, override); } catch (_error) { /* Apply for this page. */ }
            apply();
        });
    }, { once: true });
})();
