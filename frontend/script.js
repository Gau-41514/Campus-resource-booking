const API_BASE = "http://127.0.0.1:5000";

function showMessage(text, isError = false) {
  const msg = document.getElementById("message");
  msg.textContent = text;
  msg.style.color = isError ? "red" : "green";
}

/* ---------- LOAD RESOURCES ---------- */
async function loadResources() {
  try {
    const res = await fetch(`${API_BASE}/resources`);
    const data = await res.json();

    const list = document.getElementById("resourceList");
    list.innerHTML = "";

    if (!Array.isArray(data)) {
      showMessage("Invalid resources response", true);
      return;
    }

    data.forEach(r => {
      const li = document.createElement("li");
      li.textContent = `${r.id} - ${r.name} (${r.type})`;
      list.appendChild(li);
    });
  } catch (err) {
    showMessage("Failed to load resources", true);
  }
}

/* ---------- LOAD BOOKINGS ---------- */
async function loadBookings() {
  try {
    const res = await fetch(`${API_BASE}/bookings`);
    const data = await res.json();

    const list = document.getElementById("bookingList");
    list.innerHTML = "";

    if (!Array.isArray(data)) {
      showMessage("Invalid bookings response", true);
      return;
    }

    if (data.length === 0) {
      list.innerHTML = "<li>No bookings yet</li>";
      return;
    }

    data.forEach(b => {
      const li = document.createElement("li");
      li.textContent = `${b.resource} | ${b.start_time} → ${b.end_time} | ${b.status}`;
      list.appendChild(li);
    });
  } catch (err) {
    showMessage("Server error while loading bookings", true);
  }
}

/* ---------- CREATE BOOKING ---------- */
document.getElementById("bookingForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const payload = {
    user_id: Number(userId.value),
    resource_id: Number(resourceId.value),
    start_time: startTime.value,
    end_time: endTime.value
  };

  try {
    const res = await fetch(`${API_BASE}/bookings`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();

    if (!res.ok) {
      showMessage(data.error || "Booking failed", true);
      return;
    }

    showMessage("Booking created successfully");
    loadBookings();
  } catch {
    showMessage("Cannot reach server", true);
  }
});

/* ---------- INIT ---------- */
loadResources();
loadBookings();
