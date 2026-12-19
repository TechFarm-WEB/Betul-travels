const CONFIG = {
  whatsappNumber: "919999999999", // Replace with active Betul Travels WhatsApp number (with country code, no +)
  instagramUrl: "https://www.instagram.com/betultravels_/",
  bookingEndpoint: "", // Leave empty to fall back to WhatsApp
};

// Mobile Navigation Toggle
const menuToggle = document.getElementById("menuToggle");
const mainNav = document.getElementById("mainNav");

if (menuToggle && mainNav) {
  menuToggle.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("is-open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
  });

  mainNav.querySelectorAll("a, button").forEach((el) => {
    el.addEventListener("click", () => {
      mainNav.classList.remove("is-open");
      menuToggle.setAttribute("aria-expanded", "false");
    });
  });
}

// Horizontal Carousel Controls
function setupScrollButtons(trackId, prevId, nextId) {
  const track = document.getElementById(trackId);
  const prevBtn = document.getElementById(prevId);
  const nextBtn = document.getElementById(nextId);

  if (!track || !prevBtn || !nextBtn) return;

  const getStep = () => Math.max(280, Math.round(track.clientWidth * 0.75));

  prevBtn.addEventListener("click", () => {
    track.scrollBy({ left: -getStep(), behavior: "smooth" });
  });

  nextBtn.addEventListener("click", () => {
    track.scrollBy({ left: getStep(), behavior: "smooth" });
  });
}

setupScrollButtons("fleetTrack", "fleetPrev", "fleetNext");
setupScrollButtons("placesTrack", "placesPrev", "placesNext");

// Set current year in footer
const yearEl = document.getElementById("currentYear");
if (yearEl) {
  yearEl.textContent = String(new Date().getFullYear());
}

// Local IST Date Helper (avoids UTC shift between midnight and 05:30 AM IST)
function getTodayIST() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(new Date());

  const map = Object.fromEntries(parts.map((p) => [p.type, p.value]));
  return `${map.year}-${map.month}-${map.day}`;
}

// Booking Dialog & Validation
const bookingDialog = document.getElementById("bookingDialog");
const bookingForm = document.getElementById("bookingForm");
const closeDialogBtn = document.getElementById("closeDialog");
const cancelBookingBtn = document.getElementById("cancelBooking");
const pickupDateInput = document.getElementById("pickupDate");
const serviceSelect = document.getElementById("serviceType");
const vehicleSelect = document.getElementById("vehicleType");

if (pickupDateInput) {
  const todayIST = getTodayIST();
  pickupDateInput.min = todayIST;
  pickupDateInput.value = todayIST;
}

document.querySelectorAll("[data-open-booking]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const presetService = btn.getAttribute("data-service");
    const presetVehicle = btn.getAttribute("data-vehicle");

    if (presetService && serviceSelect) {
      serviceSelect.value = presetService;
    }
    if (presetVehicle && vehicleSelect) {
      vehicleSelect.value = presetVehicle;
    }

    if (bookingDialog && typeof bookingDialog.showModal === "function") {
      bookingDialog.showModal();
    }
  });
});

function closeBooking() {
  if (bookingDialog && bookingDialog.open) {
    bookingDialog.close();
  }
}

closeDialogBtn?.addEventListener("click", closeBooking);
cancelBookingBtn?.addEventListener("click", closeBooking);

bookingDialog?.addEventListener("click", (e) => {
  if (e.target === bookingDialog) closeBooking();
});

function setFieldError(input, errId, message) {
  const errEl = document.getElementById(errId);
  if (message) {
    input.setAttribute("aria-invalid", "true");
    if (errEl) errEl.textContent = message;
    return false;
  }
  input.removeAttribute("aria-invalid");
  if (errEl) errEl.textContent = "";
  return true;
}

bookingForm?.addEventListener("submit", (e) => {
  e.preventDefault();

  const nameInput = document.getElementById("custName");
  const phoneInput = document.getElementById("custPhone");
  const pickupInput = document.getElementById("pickupLocation");
  const dropInput = document.getElementById("dropLocation");
  const dateInput = document.getElementById("pickupDate");
  const timeInput = document.getElementById("pickupTime");

  const cleanedPhone = phoneInput.value
    .replace(/[\s\-+]/g, "")
    .replace(/^91(?=\d{10}$)/, "");

  let valid = true;
  valid =
    setFieldError(
      nameInput,
      "err-name",
      nameInput.value.trim().length < 2 ? "Please enter your name." : "",
    ) && valid;
  valid =
    setFieldError(
      phoneInput,
      "err-phone",
      !/^\d{10}$/.test(cleanedPhone)
        ? "Enter a valid 10-digit mobile number."
        : "",
    ) && valid;
  valid =
    setFieldError(
      pickupInput,
      "err-pickup",
      !pickupInput.value.trim() ? "Pickup location is required." : "",
    ) && valid;
  valid =
    setFieldError(
      dropInput,
      "err-drop",
      !dropInput.value.trim() ? "Destination is required." : "",
    ) && valid;
  valid =
    setFieldError(
      dateInput,
      "err-date",
      !dateInput.value ? "Select a pickup date." : "",
    ) && valid;
  valid =
    setFieldError(
      timeInput,
      "err-time",
      !timeInput.value ? "Select a pickup time." : "",
    ) && valid;

  if (!valid) return;

  const message = [
    "Hello Betul Travels, I would like to book a ride:",
    `• Name: ${nameInput.value.trim()}`,
    `• Phone: ${cleanedPhone}`,
    `• Service: ${serviceSelect.value}`,
    `• Vehicle: ${vehicleSelect.value}`,
    `• Pickup: ${pickupInput.value.trim()}`,
    `• Destination: ${dropInput.value.trim()}`,
    `• Date & Time: ${dateInput.value} at ${timeInput.value}`,
  ].join("\n");

  const waUrl = `https://wa.me/${CONFIG.whatsappNumber}?text=${encodeURIComponent(message)}`;
  window.open(waUrl, "_blank", "noopener,noreferrer");
  closeBooking();
});
