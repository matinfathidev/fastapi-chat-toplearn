const API = "http://localhost:8000";
let token = localStorage.getItem("token");
let currentUser = null;
let ws = null;

const el = id => document.getElementById(id);

function showTab(name) {
  ["login", "register"].forEach(n => {
    el(n).classList.toggle("active", n === name);
    el(n).classList.toggle("hidden", n !== name);
  });
  Array.from(el("auth").querySelectorAll(".tab")).forEach(b => {
    b.classList.toggle("active", b.textContent.toLowerCase().includes(name));
  });
}

async function login() {
  const username = el("login-user").value;
  const password = el("login-pass").value;
  const res = await fetch(`${API}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await res.json();
  if (res.ok) {
    token = data.access_token;
    localStorage.setItem("token", token);
    el("login-msg").className = "msg ok";
    el("login-msg").textContent = "Logged in";
    loadMe();
  } else {
    el("login-msg").className = "msg error";
    el("login-msg").textContent = data.detail || "Login failed";
  }
}

async function register() {
  const username = el("reg-user").value;
  const password = el("reg-pass").value;
  const res = await fetch(`${API}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await res.json();
  if (res.ok) {
    el("reg-msg").className = "msg ok";
    el("reg-msg").textContent = "Registered, please login";
    showTab("login");
  } else {
    el("reg-msg").className = "msg error";
    el("reg-msg").textContent = data.detail || "Register failed";
  }
}

async function loadMe() {
  const res = await fetch(`${API}/me`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) return;
  currentUser = await res.json();
  el("chat-user").textContent = currentUser.username;
  el("auth").classList.add("hidden");
  el("chat").classList.remove("hidden");
  loadMessages();
  connectWs();
}

async function loadMessages() {
  const res = await fetch(`${API}/messages`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await res.json();
  renderMessages(data.messages || []);
}

function renderMessages(messages) {
  const box = el("messages");
  box.innerHTML = "";
  messages.forEach(m => {
    const div = document.createElement("div");
    div.className = "msg-item" + (m.sender_id === currentUser.id ? " self" : "");
    div.textContent = `${m.sender_id}: ${m.content}`;
    box.appendChild(div);
  });
  box.scrollTop = box.scrollHeight;
}

function connectWs() {
  ws = new WebSocket(`ws://localhost:8000/ws/${currentUser.id}`);
  ws.onopen = () => console.log("WS connected");
  ws.onmessage = (event) => {
    const div = document.createElement("div");
    div.className = "msg-item";
    div.textContent = event.data;
    el("messages").appendChild(div);
    el("messages").scrollTop = el("messages").scrollHeight;
  };
  ws.onclose = () => console.log("WS closed");
}

async function sendMessage() {
  const input = el("msg-input");
  const content = input.value.trim();
  if (!content) return;
  await fetch(`${API}/messages`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ content, sender_id: currentUser.id }),
  });
  const div = document.createElement("div");
  div.className = "msg-item self";
  div.textContent = `You: ${content}`;
  el("messages").appendChild(div);
  el("messages").scrollTop = el("messages").scrollHeight;
  input.value = "";
}

async function fetchGraphQLUsers() {
  const res = await fetch(`${API}/graphql`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query: "{ users { id username } }" }),
  });
  const data = await res.json();
  const users = data.data && data.data.users;
  el("gql-msg").className = "msg ok";
  el("gql-msg").textContent = users ? `GraphQL users: ${users.map(u => u.username).join(", ")}` : "GraphQL error";
}

function logout() {
  token = null;
  currentUser = null;
  localStorage.removeItem("token");
  if (ws) ws.close();
  el("chat").classList.add("hidden");
  el("auth").classList.remove("hidden");
  el("login-user").value = "";
  el("login-pass").value = "";
}

// Init
if (token) loadMe();
