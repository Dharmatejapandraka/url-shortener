const form = document.getElementById("shorten-form");
const input = document.getElementById("long-url");
const result = document.getElementById("result");
const errorBox = document.getElementById("error");
const shortLink = document.getElementById("short-url-link");
const copyBtn = document.getElementById("copy-btn");
const historyList = document.getElementById("history-list");

// Load history from memory for this session
let history = [];

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const longUrl = input.value.trim();
  hideError();
  result.classList.add("hidden");

  if (!longUrl) return;

  try {
    const res = await fetch("/api/shorten", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: longUrl }),
    });

    const data = await res.json();

    if (!res.ok) {
      showError(data.error || "Something went wrong. Please try again.");
      return;
    }

    shortLink.href = data.short_url;
    shortLink.textContent = data.short_url;
    result.classList.remove("hidden");
    copyBtn.textContent = "Copy";
    copyBtn.classList.remove("copied");

    addToHistory(data.short_url, data.long_url);
    input.value = "";
  } catch (err) {
    showError("Could not reach the server. Is it running?");
  }
});

copyBtn.addEventListener("click", () => {
  navigator.clipboard.writeText(shortLink.href).then(() => {
    copyBtn.textContent = "Copied!";
    copyBtn.classList.add("copied");
    setTimeout(() => {
      copyBtn.textContent = "Copy";
      copyBtn.classList.remove("copied");
    }, 1500);
  });
});

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function hideError() {
  errorBox.classList.add("hidden");
}

function addToHistory(shortUrl, longUrl) {
  history.unshift({ shortUrl, longUrl });
  history = history.slice(0, 8);
  renderHistory();
}

function renderHistory() {
  historyList.innerHTML = "";
  history.forEach((item) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <a href="${item.shortUrl}" target="_blank">${item.shortUrl}</a>
      <span class="original">${item.longUrl}</span>
    `;
    historyList.appendChild(li);
  });
}
