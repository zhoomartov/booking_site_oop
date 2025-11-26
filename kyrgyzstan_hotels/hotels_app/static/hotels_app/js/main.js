// ============ MOBILE NAV ============
function toggleMobileMenu() {
    const navMenu = document.querySelector('.nav-menu');
    const toggle = document.querySelector('.nav-toggle');
    if (!navMenu || !toggle) return;

    navMenu.classList.toggle('nav-menu-open');
    toggle.classList.toggle('open');
}

// ============ NOTIFICATIONS ============
function showNotification(message, type = 'info') {
    let container = document.querySelector('.messages-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'messages-container';
        document.body.appendChild(container);
    }

    const el = document.createElement('div');
    el.className = `message message-${type}`;
    el.innerHTML = `
        <span>${message}</span>
        <button class="message-close" type="button" aria-label="Закрыть">×</button>
    `;
    container.appendChild(el);

    const closeBtn = el.querySelector('.message-close');
    closeBtn.addEventListener('click', () => el.remove());

    setTimeout(() => {
        if (el.parentNode) el.remove();
    }, 5000);
}

// ============ PROFILE TABS ============
function showTab(tabName) {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabButtons.forEach((btn) => {
        const isActive = btn.getAttribute('onclick')?.includes(`'${tabName}'`);
        btn.classList.toggle('active', !!isActive);
    });

    tabContents.forEach((block) => {
        block.classList.toggle('active', block.id === `${tabName}-tab`);
    });
}

// ============ BOOKING PRICE CALCULATOR ============
function initBookingPriceCalculator(pricePerNight) {
    const checkInInput = document.querySelector('input[name="check_in"]');
    const checkOutInput = document.querySelector('input[name="check_out"]');
    const nightsEl = document.getElementById('nights-count');
    const totalEl = document.getElementById('total-price');
    const pricePerNightEl = document.getElementById('price-per-night');

    if (!checkInInput || !checkOutInput || !nightsEl || !totalEl) {
        return;
    }

    if (pricePerNightEl) {
        pricePerNightEl.textContent = `${Math.round(pricePerNight)} сом`;
    }

    function calculate() {
        const inVal = checkInInput.value;
        const outVal = checkOutInput.value;

        const inDate = new Date(inVal);
        const outDate = new Date(outVal);

        if (!inVal || !outVal || isNaN(inDate) || isNaN(outDate) || outDate <= inDate) {
            nightsEl.textContent = '0';
            totalEl.textContent = '0 сом';
            return;
        }

        const MS_PER_DAY = 24 * 60 * 60 * 1000;
        const diff = outDate.getTime() - inDate.getTime();
        const nights = Math.round(diff / MS_PER_DAY);

        const total = nights * pricePerNight;

        nightsEl.textContent = nights.toString();
        totalEl.textContent = `${total.toLocaleString('ru-RU')} сом`;
    }

    checkInInput.addEventListener('change', calculate);
    checkOutInput.addEventListener('change', calculate);

    calculate();
}

// ============ INIT ============

document.addEventListener('DOMContentLoaded', function () {
    // Закрытие уведомлений по клику (если они сгенерированы сервером)
    document.querySelectorAll('.message-close').forEach((btn) => {
        btn.addEventListener('click', () => {
            const parent = btn.closest('.message');
            if (parent) parent.remove();
        });
    });
});

/* ================================
    НАВИГАЦИЯ (Mobile / Desktop)
================================ */

// Элементы
const navToggle = document.querySelector('.nav-toggle');
const navMenu = document.querySelector('#nav-menu');
let menuOpen = false;

// Открытие/закрытие меню
function toggleMobileMenu() {
    menuOpen = !menuOpen;

    navMenu.classList.toggle('open', menuOpen);
    navToggle.classList.toggle('open', menuOpen);

    navToggle.setAttribute('aria-expanded', menuOpen ? 'true' : 'false');
}

// Закрытие меню
function closeMobileMenu() {
    menuOpen = false;
    navMenu.classList.remove('open');
    navToggle.classList.remove('open');
    navToggle.setAttribute('aria-expanded', 'false');
}

// Закрытие при клике вне меню
document.addEventListener('click', (e) => {
    if (!menuOpen) return;

    const isMenuClick = navMenu.contains(e.target);
    const isToggleClick = navToggle.contains(e.target);

    if (!isMenuClick && !isToggleClick) {
        closeMobileMenu();
    }
});

// Закрытие по ESC
document.addEventListener('keydown', (e) => {
    if (e.key === "Escape" && menuOpen) {
        closeMobileMenu();
    }
});

/* ================================
    STICKY NAVBAR + SHADOW
================================ */

const navbar = document.querySelector('.navbar');

function handleScrollNavbar() {
    if (window.scrollY > 10) {
        navbar.classList.add('navbar-scrolled');
    } else {
        navbar.classList.remove('navbar-scrolled');
    }
}

window.addEventListener('scroll', handleScrollNavbar);

/* ================================
    AUTO CLOSE MENU ON RESIZE
================================ */

window.addEventListener('resize', () => {
    if (window.innerWidth > 900 && menuOpen) {
        closeMobileMenu();
    }
});
/* --- HOTEL GALLERY SWITCH --- */
function changeHotelImage(url) {
    document.getElementById("main-hotel-image").src = url;
}


/* --- ROOM SLIDER --- */
function slideRoom(roomId, direction) {
    const slider = document.getElementById(`room-slider-${roomId}`);
    const width = slider.clientWidth;
    slider.scrollLeft += width * direction;
}
<script>
/* ---- ГЛАВНОЕ ФОТО ---- */
function changeHotelImage(url) {
    document.getElementById("main-hotel-image").src = url;
}

/* ---- ЛАЙТБОКС ---- */
function openLightbox(src) {
    document.getElementById("lightbox-img").src = src;
    document.getElementById("lightbox").classList.add("active");
}

function closeLightbox() {
    document.getElementById("lightbox").classList.remove("active");
}
</script>
