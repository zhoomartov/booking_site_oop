// =============================
// MOBILE NAVIGATION
// =============================

const navToggle = document.querySelector('.nav-toggle');
const navMenu = document.querySelector('#nav-menu');
let menuOpen = false;

function toggleMobileMenu() {
    menuOpen = !menuOpen;
    navMenu.classList.toggle('open', menuOpen);
    navToggle.classList.toggle('open', menuOpen);
    navToggle.setAttribute('aria-expanded', menuOpen ? 'true' : 'false');
}

function closeMobileMenu() {
    menuOpen = false;
    navMenu.classList.remove('open');
    navToggle.classList.remove('open');
    navToggle.setAttribute('aria-expanded', 'false');
}

document.addEventListener('click', (e) => {
    if (!menuOpen) return;
    if (!navMenu.contains(e.target) && !navToggle.contains(e.target)) {
        closeMobileMenu();
    }
});

document.addEventListener('keydown', (e) => {
    if (e.key === "Escape" && menuOpen) closeMobileMenu();
});

window.addEventListener('resize', () => {
    if (window.innerWidth > 900 && menuOpen) closeMobileMenu();
});


// =============================
// DJANGO NOTIFICATIONS
// =============================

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
        <button class="message-close" type="button">×</button>
    `;

    container.appendChild(el);

    el.querySelector('.message-close').addEventListener('click', () => el.remove());

    setTimeout(() => el.remove(), 5000);
}


// =============================
// PROFILE TABS
// =============================

function showTab(tabName) {
    document.querySelectorAll('.tab-btn').forEach((btn) => {
        const isActive = btn.getAttribute('onclick')?.includes(`'${tabName}'`);
        btn.classList.toggle('active', !!isActive);
    });

    document.querySelectorAll('.tab-content').forEach((content) => {
        content.classList.toggle('active', content.id === `${tabName}-tab`);
    });
}


// =============================
// BOOKING PRICE CALCULATOR
// =============================

function initBookingPriceCalculator(pricePerNight) {
    const checkInInput = document.querySelector('input[name="check_in"]');
    const checkOutInput = document.querySelector('input[name="check_out"]');
    const nightsEl = document.getElementById('nights-count');
    const totalEl = document.getElementById('total-price');
    const pricePerNightEl = document.getElementById('price-per-night');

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

        const diff = outDate.getTime() - inDate.getTime();
        const nights = Math.round(diff / (1000 * 60 * 60 * 24));
        const total = nights * pricePerNight;

        nightsEl.textContent = nights;
        totalEl.textContent = `${total.toLocaleString('ru-RU')} сом`;
    }

    checkInInput.addEventListener('change', calculate);
    checkOutInput.addEventListener('change', calculate);
    calculate();
}


// =============================
// STICKY NAVBAR SHADOW
// =============================

const navbar = document.querySelector('.navbar');

function handleScrollNavbar() {
    if (window.scrollY > 10) navbar.classList.add('navbar-scrolled');
    else navbar.classList.remove('navbar-scrolled');
}

window.addEventListener('scroll', handleScrollNavbar);


// =============================
// HOTEL GALLERY
// =============================

function changeHotelImage(url) {
    const img = document.getElementById("main-hotel-image");
    if (img) img.src = url;
}


// =============================
// LIGHTBOX
// =============================

function openLightbox(src) {
    const lightbox = document.getElementById("lightbox");
    const img = document.getElementById("lightbox-img");

    if (lightbox && img) {
        img.src = src;
        lightbox.classList.add("active");
    }
}

function closeLightbox() {
    const lightbox = document.getElementById("lightbox");
    if (lightbox) lightbox.classList.remove("active");
}


// =============================
// ROOM SLIDER
// =============================

function slideRoom(roomId, direction) {
    const slider = document.getElementById(`room-slider-${roomId}`);
    if (slider) {
        const width = slider.clientWidth;
        slider.scrollLeft += width * direction;
    }
}


// =============================
// INIT ON PAGE LOAD
// =============================

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.message-close').forEach((btn) => {
        btn.addEventListener('click', () => btn.closest('.message').remove());
    });
});
