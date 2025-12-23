const API_BASE = "http://127.0.0.1:5000";

// Load resources
async function loadResources() {
  const res = await fetch(`${API_BASE}/resources`);
  const resources = await res.json();

  const list = document.getElementById("resourceList");
  list.innerHTML = "";

  resources.forEach(r => {
    const li = document.createElement("li");
    li.textContent = `ID: ${r.id} | ${r.name} (${r.type})`;
    list.appendChild(li);
  });
}

// Load bookings
async function loadBookings() {
  const res = await fetch(`${API_BASE}/bookings`);
  const bookings = await res.json();

  const list = document.getElementById("bookingList");
  list.innerHTML = "";

  bookings.forEach(b => {
    const li = document.createElement("li");
    li.innerHTML = `
      Booking #${b.id} | ${b.resource} | ${b.user} <br/>
      ${b.start_time} → ${b.end_time} | Status: ${b.status}
      <br/>
      <button onclick="updateStatus(${b.id}, 'approved')">Approve</button>
      <button onclick="updateStatus(${b.id}, 'rejected')">Reject</button>
    `;
    list.appendChild(li);
  });
}

// Create booking
document.getElementById("bookingForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const userId = document.getElementById("userId").value;
  const resourceId = document.getElementById("resourceId").value;
  const startTime = document.getElementById("startTime").value;
  const endTime = document.getElementById("endTime").value;

  await fetch(`${API_BASE}/bookings`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      user_id: Number(userId),
      resource_id: Number(resourceId),
      start_time: startTime,
      end_time: endTime
    })
  });

  document.getElementById("bookingForm").reset();
  loadBookings();
});

// Update booking status
async function updateStatus(id, status) {
  await fetch(`${API_BASE}/bookings/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status })
  });

  loadBookings();
}

// Initial load
loadResources();
loadBookings();
