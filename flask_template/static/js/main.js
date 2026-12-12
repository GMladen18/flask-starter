// Site-wide JavaScript. Loaded on every page by base.html (with `defer`).
// JavaScript only enhances: every page and form still works without it.

document.documentElement.classList.add("js");

const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let deferredInstallPrompt = null;

window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    deferredInstallPrompt = event;
    document.querySelectorAll("[data-install-app]").forEach((button) => {
        button.hidden = false;
    });
});

window.addEventListener("appinstalled", () => {
    document.querySelectorAll("[data-install-app]").forEach((button) => {
        button.hidden = true;
    });
});

document.addEventListener("DOMContentLoaded", () => {
    setupMobileMenu();
    setupConfirmations();
    setupPlaceFields();
    setupPendingButtons();
    setupScrollProgress();
    setupReveal();
    setupCountUp();
    setupInstallButton();
    registerServiceWorker();
});

function setupInstallButton() {
    document.querySelectorAll("[data-install-app]").forEach((button) => {
        button.addEventListener("click", async () => {
            if (!deferredInstallPrompt) {
                return;
            }
            deferredInstallPrompt.prompt();
            await deferredInstallPrompt.userChoice;
            deferredInstallPrompt = null;
            button.hidden = true;
        });
    });
}

function registerServiceWorker() {
    if (!("serviceWorker" in navigator) || window.location.protocol !== "https:") {
        return;
    }
    window.addEventListener("load", () => {
        navigator.serviceWorker.register("/sw.js").catch(() => undefined);
    });
}

function setupMobileMenu() {
    const toggle = document.querySelector('[data-action="nav-toggle"]');
    const nav = document.getElementById("site-nav");
    if (!toggle || !nav) {
        return;
    }
    toggle.addEventListener("click", () => {
        const isOpen = nav.classList.toggle("is-open");
        toggle.setAttribute("aria-expanded", String(isOpen));
    });

    document.addEventListener("click", (event) => {
        if (!nav.classList.contains("is-open")) {
            return;
        }
        if (nav.contains(event.target) || toggle.contains(event.target)) {
            return;
        }
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
    });
}

function setupConfirmations() {
    document.querySelectorAll("form[data-confirm]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            const message = form.getAttribute("data-confirm");
            if (message && !window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
}

function setupPlaceFields() {
    document.querySelectorAll("[data-format-select]").forEach((select) => {
        const form = select.closest("form");
        if (!form) {
            return;
        }
        const field = form.querySelector("[data-place-field]");
        if (!field) {
            return;
        }
        const refresh = () => {
            field.hidden = select.value !== "in_person";
        };
        select.addEventListener("change", refresh);
        refresh();
    });
}

function setupPendingButtons() {
    document.querySelectorAll("form").forEach((form) => {
        form.addEventListener("submit", () => {
            if (form.hasAttribute("data-confirm")) {
                return;
            }
            const button = form.querySelector('button[type="submit"]');
            if (!button || button.disabled) {
                return;
            }
            button.setAttribute("aria-busy", "true");
            button.dataset.originalText = button.textContent;
            button.textContent = "Изпращане…";
        });
    });
}

function setupScrollProgress() {
    const bar = document.querySelector("[data-scroll-progress]");
    if (!bar) {
        return;
    }
    let scheduled = false;
    const update = () => {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        const progress = max > 0 ? Math.min(1, window.scrollY / max) : 0;
        bar.style.transform = `scaleX(${progress})`;
        scheduled = false;
    };
    const request = () => {
        if (!scheduled) {
            scheduled = true;
            window.requestAnimationFrame(update);
        }
    };
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    update();
}

function setupReveal() {
    const items = document.querySelectorAll("[data-reveal]");
    if (!items.length) {
        return;
    }
    if (REDUCED_MOTION || !("IntersectionObserver" in window)) {
        items.forEach((item) => item.classList.add("is-visible"));
        return;
    }
    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.08, rootMargin: "0px 0px -8% 0px" }
    );
    items.forEach((item) => observer.observe(item));
}

function setupCountUp() {
    const numbers = document.querySelectorAll("[data-count]");
    if (!numbers.length) {
        return;
    }
    if (REDUCED_MOTION || !("IntersectionObserver" in window)) {
        return;
    }
    const formatter = new Intl.NumberFormat("bg-BG");
    const animate = (element) => {
        const target = Number(element.dataset.count);
        if (!Number.isFinite(target) || target === 0) {
            return;
        }
        const duration = 1100;
        const started = performance.now();
        const frame = (now) => {
            const progress = Math.min(1, (now - started) / duration);
            const eased = 1 - Math.pow(1 - progress, 3);
            element.textContent = formatter.format(Math.round(target * eased));
            if (progress < 1) {
                window.requestAnimationFrame(frame);
            }
        };
        element.textContent = "0";
        window.requestAnimationFrame(frame);
    };
    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    animate(entry.target);
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.5 }
    );
    numbers.forEach((number) => observer.observe(number));
}
