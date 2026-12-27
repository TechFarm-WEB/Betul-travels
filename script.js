/* Betul Travels – Booking enquiry functionality */

const CONFIG = {
  phoneDisplay: "74708 37234",
  whatsapp: "917470837234",
  email: "betultravels123@gmail.com",

  // Backend API URL can be added here in future.
  bookingEndpoint: "",

  // Add verified vehicle rates here.
  // null means rate is not published.
  startingRates: {
    "Ertiga": null,
    "Dzire": null,
    "New Model Dzire": null,
    "XUV700": null,
    "Bolero": null,
    "Traveller Mini Bus": null
  }
};

const $ = (selector, root = document) =>
  root.querySelector(selector);


/* MOBILE MENU */

const nav = $("#mainNav");
const menuToggle = $("#menuToggle");

menuToggle.addEventListener("click", () => {
  const isOpen = nav.classList.toggle("open");

  menuToggle.setAttribute(
    "aria-expanded",
    String(isOpen)
  );
});

nav.querySelectorAll("a").forEach(link => {
  link.addEventListener("click", () => {
    nav.classList.remove("open");

    menuToggle.setAttribute(
      "aria-expanded",
      "false"
    );
  });
});


/* CURRENT YEAR */

$("#year").textContent = new Date().getFullYear();


/* BOOKING POPUP */

const dialog = $("#bookingDialog");
const form = $("#bookingForm");
const success = $("#successState");

const today = new Date();

const localToday = new Date(
  today.getTime() -
  today.getTimezoneOffset() * 60000
).toISOString().slice(0, 10);

form.elements.date.min = localToday;


/* OPEN BOOKING FORM */

function openBooking(service, vehicle) {

  form.hidden = false;
  success.hidden = true;

  form.reset();

  form.elements.service.value =
    service || "Local Taxi";

  if (vehicle) {
    form.elements.vehicle.value = vehicle;
  }

  form.elements.date.min = localToday;

  $("#formError").textContent = "";

  dialog.showModal();
}


/* ALL BOOKING BUTTONS - INCLUDING DYNAMIC VEHICLES */

document.addEventListener("click", event => {

  const button = event.target.closest("[data-book]");

  if (!button) return;

  openBooking(
    button.dataset.book,
    button.dataset.vehicle
  );

});


/* CLOSE POPUP */

$("#closeDialog").addEventListener("click", () => {
  dialog.close();
});

$("#doneClose").addEventListener("click", () => {
  dialog.close();
});

dialog.addEventListener("click", event => {

  if (event.target === dialog) {
    dialog.close();
  }

});


/* FORM VALIDATION */

function validate(data) {

  if (
    !data.pickup.trim() ||
    !data.drop.trim() ||
    !data.name.trim()
  ) {

    return "कृपया अपना नाम, कहां से जाना है और कहां जाना है — ये जानकारी भरें।";

  }

  if (data.name.trim().length < 2) {

    return "कृपया अपना सही नाम लिखें।";

  }

  if (data.date && data.date < localToday) {

    return "यात्रा की तारीख आज से पहले की नहीं हो सकती।";

  }

  const mobileNumber = data.phone.replace(
    /[\s-]/g,
    ""
  );

  if (
    !/^(?:\+91|91|0)?[6-9]\d{9}$/.test(mobileNumber)
  ) {

    return "कृपया 10 अंकों का सही मोबाइल नंबर लिखें।";

  }

  return "";

}


/* SEND BOOKING ENQUIRY */

async function submitBooking(data) {

  if (CONFIG.bookingEndpoint) {

    const response = await fetch(
      CONFIG.bookingEndpoint,
      {
        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify(data)
      }
    );

    if (!response.ok) {

      throw new Error(
        `Booking API returned ${response.status}`
      );

    }

    return response.json();

  }


  /*
    Frontend-only mode:
    Opens WhatsApp with the customer's enquiry.
    This does not confirm an actual booking.
  */

  const message = [

    "Hello Betul Travels, I would like to enquire about a booking.",

    `Service: ${data.service}`,

    `Vehicle: ${data.vehicle}`,

    `Pickup: ${data.pickup}`,

    `Destination: ${data.drop}`,

    `Date: ${data.date || "Not specified"}`,

    `Time: ${data.time || "Not specified"}`,

    `Name: ${data.name}`,

    `Mobile: ${data.phone}`

  ].join("\n");


  window.open(
    `https://wa.me/${CONFIG.whatsapp}?text=${encodeURIComponent(message)}`,
    "_blank",
    "noopener,noreferrer"
  );

  return {
    channel: "whatsapp"
  };

}


/* FORM SUBMISSION */

form.addEventListener("submit", async event => {

  event.preventDefault();

  const data = Object.fromEntries(
    new FormData(form)
  );

  data.phone = data.phone.replace(
    /[\s-]/g,
    ""
  );

  const error = validate(data);

  $("#formError").textContent = error;

  if (error) {
    return;
  }

  const button = $("#submitBooking");

  button.disabled = true;

  button.textContent = "जानकारी भेजी जा रही है…";

  try {

    const result = await submitBooking(data);

    if (result?.reference) {

      $(".success-state p").textContent =
        `Your enquiry reference is ${result.reference}. Our team will contact you after reviewing availability and fare.`;

    }

    form.hidden = true;

    success.hidden = false;

  } catch (err) {

    $("#formError").textContent =
      "अभी जानकारी नहीं भेज पाए। दोबारा कोशिश करें या 74708 37234 पर कॉल करें।";

    console.error(
      "Booking enquiry error:",
      err
    );

  } finally {

    button.disabled = false;

    button.textContent = "WhatsApp पर भेजें ↗";

  }

});


/* IMAGE ERROR HANDLING */

document.querySelectorAll("img").forEach(img => {

  img.addEventListener(
    "error",
    () => {

      img.style.visibility = "hidden";

      img.parentElement.classList.add(
        "image-unavailable"
      );

    },
    { once: true }
  );

});


/* LOAD ACTIVE VEHICLES FROM DATABASE */

async function loadPublicVehicles() {

  const fleetGrid = $("#fleetGrid");
  const vehicleSelect = form.elements.vehicle;

  if (!fleetGrid) return;

  try {

    const response = await fetch("/api/public/vehicles");

    if (!response.ok) {
      throw new Error("Vehicles could not be loaded");
    }

    const result = await response.json();

    const vehicles = Array.isArray(result)
      ? result
      : (result.vehicles || result.data || []);

    fleetGrid.replaceChildren();

    if (vehicles.length === 0) {
      fleetGrid.textContent = "अभी कोई गाड़ी उपलब्ध नहीं है।";
      return;
    }

    // Update booking form vehicle options
    vehicleSelect.replaceChildren();

    const defaultOption = document.createElement("option");
    defaultOption.value = "Any suitable vehicle";
    defaultOption.textContent = "कोई सही गाड़ी";

    vehicleSelect.appendChild(defaultOption);

    vehicles.forEach(vehicle => {

      const name = vehicle.name;
      const category = vehicle.category || "Vehicle";
      const seats = vehicle.seating_capacity || vehicle.seats || "";
      const description = vehicle.description || "";
      const imagePath = vehicle.image || vehicle.image_url || "";

      // Add vehicle to booking dropdown
      const option = document.createElement("option");
      option.value = name;
      option.textContent = name;

      vehicleSelect.appendChild(option);

      // Create vehicle card
      const card = document.createElement("article");
      card.className = "fleet-card";

      const photo = document.createElement("div");
      photo.className = "fleet-photo";

      const img = document.createElement("img");
      img.src = imagePath;
      img.alt = name;

      img.addEventListener("error", () => {
        img.style.visibility = "hidden";
        photo.classList.add("image-unavailable");
      }, { once: true });

      const categoryLabel = document.createElement("span");
      categoryLabel.textContent = category;

      photo.append(img, categoryLabel);

      const info = document.createElement("div");
      info.className = "fleet-info";

      const heading = document.createElement("h3");
      heading.textContent = name;

      const details = document.createElement("p");
      details.textContent = description +
        (seats ? ` | ${seats} Seater` : "");

      const bookButton = document.createElement("button");
      bookButton.dataset.vehicle = name;
      bookButton.dataset.book = "Outstation";
      bookButton.textContent = "किराया पूछें ↗";

      info.append(heading, details, bookButton);
      card.append(photo, info);

      fleetGrid.appendChild(card);

    });

  } catch (error) {

    console.error("Vehicle loading error:", error);

    fleetGrid.textContent =
      "गाड़ियों की जानकारी लोड नहीं हो पाई। कृपया बाद में कोशिश करें।";

  }

}

loadPublicVehicles();