// One helper handles successful replies, HTTP errors and network failures.
// It never throws, so callers can always restore the last saved state.
async function api(method, url, body) {
  const options = { method, headers: {} };

  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }

  try {
    const response = await fetch(url, options);
    const data = await response.json().catch(() => null);
    return { ok: response.ok, status: response.status, data };
  } catch (error) {
    return {
      ok: false,
      status: 0,
      data: { error: "Cannot reach the server. Check your connection and try again." }
    };
  }
}

function errorText(data) {
  if (data && typeof data.error === "string") return data.error;
  if (data && data.errors && typeof data.errors === "object") {
    return Object.values(data.errors).join(" ");
  }
  return "Something went wrong. Please try again.";
}

const grid = document.getElementById("members");
const message = document.getElementById("message");
const availableCount = document.getElementById("available-count");
const totalCount = document.getElementById("total-count");

// This array contains only states confirmed by the server.
let members = [];

function showMessage(text, type = "error") {
  message.textContent = text;
  message.className = `message ${type}`;
}

function clearMessage() {
  message.textContent = "";
  message.className = "message";
}

function updateCount() {
  const available = members.filter((member) => member.available === true).length;
  availableCount.textContent = String(available);
  totalCount.textContent = String(members.length);
}

function makeCard(member) {
  const card = document.createElement("article");
  card.className = `card ${member.available ? "on" : "off"}`;

  const name = document.createElement("h2");
  name.textContent = member.name;

  const role = document.createElement("p");
  role.className = "role";
  role.textContent = member.role;

  const label = document.createElement("label");
  label.className = "availability-control";

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.setAttribute("role", "switch");
  checkbox.checked = member.available === true;
  checkbox.setAttribute("aria-label", `Available: ${member.name}`);
  checkbox.addEventListener("change", () => toggle(member.id, checkbox, card));

  const labelText = document.createElement("span");
  labelText.textContent = "Available";

  label.append(checkbox, labelText);
  card.append(name, role, label);
  return card;
}

function render() {
  grid.replaceChildren(...members.map(makeCard));
  updateCount();
}

async function toggle(id, checkbox, card) {
  const member = members.find((item) => item.id === id);
  if (!member) return;

  // Capture the requested value, then immediately return the checkbox to the
  // saved value. The card never displays an unconfirmed availability state.
  const wanted = checkbox.checked;
  const previousSavedValue = member.available;
  checkbox.checked = previousSavedValue;
  checkbox.disabled = true;
  card.classList.add("pending");
  clearMessage();

  try {
    const result = await api("PATCH", `/members/${id}`, { available: wanted });
    const replyIsValid = result.data
      && typeof result.data === "object"
      && result.data.id === id
      && typeof result.data.available === "boolean"
      && typeof result.data.name === "string"
      && typeof result.data.role === "string";

    if (result.ok && replyIsValid) {
      // Trust the value returned by the database, not the value we requested.
      const savedMember = result.data;
      members = members.map((item) => item.id === id ? savedMember : item);
      checkbox.checked = savedMember.available;
      card.classList.toggle("on", savedMember.available);
      card.classList.toggle("off", !savedMember.available);
      updateCount();
      showMessage(`${savedMember.name}'s availability was saved.`, "success");
    } else {
      checkbox.checked = previousSavedValue;
      showMessage(
        result.ok ? "The server returned an invalid reply. Please refresh and try again." : errorText(result.data),
        "error"
      );
    }
  } catch (error) {
    // Defensive fallback: api() normally catches fetch errors itself.
    checkbox.checked = previousSavedValue;
    showMessage("The update could not be saved. Please try again.", "error");
  } finally {
    card.classList.remove("pending");
    checkbox.disabled = false;
  }
}

async function loadMembers() {
  clearMessage();
  const result = await api("GET", "/members");

  if (!result.ok || !Array.isArray(result.data)) {
    grid.replaceChildren();
    showMessage(errorText(result.data), "error");
    updateCount();
    return;
  }

  const validMembers = result.data.every((member) =>
    member
    && Number.isInteger(member.id)
    && typeof member.name === "string"
    && typeof member.role === "string"
    && typeof member.available === "boolean"
  );

  if (!validMembers) {
    grid.replaceChildren();
    showMessage("The server returned team data in an unexpected format.", "error");
    updateCount();
    return;
  }

  members = result.data;
  render();
}

loadMembers();
