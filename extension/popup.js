const form = document.querySelector("#search-form");
const boxes = form.elements;
const message = document.querySelector("#message");

function readTitle() {
  const title = document.querySelector("#productTitle");
  return title ? title.textContent.trim() : "";
}

async function readPage() {
  const [tab] = await chrome.tabs.query({
    active: true,
    currentWindow: true,
  });

  if (!tab) {
    return "";
  }

  const [result] = await chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: readTitle,
  });

  return result?.result ?? "";
}

const server = "http://127.0.0.1:8001";
const results = document.querySelector("#results");

async function findShops(cache = "default") {
  const search = new URLSearchParams(new FormData(form));
  results.replaceChildren();
  message.textContent = "Looking...";
  const answer = await fetch(
    `${server}/api/search?${search}`,
    { cache },
  ).catch(() => null);
  if (!answer) {
    message.textContent = "The LocalLens server isn't running.";
    return;
  }
  if (!answer.ok) {
    message.textContent = "Check the boxes and try again.";
    return;
  }
  showShops(await answer.json());
}

function showShops(shops) {
  message.textContent = shops.length
    ? `Shops found: ${shops.length}`
    : "No shops found nearby.";
  for (const shop of shops) {
    const price = (shop.price_cents / 100).toFixed(2);
    const stock = shop.quantity
      ? `${shop.quantity} in stock`
      : "Out of stock";
    const row = document.createElement("li");
    const name = document.createElement("h2");
    const item = document.createElement("p");
    const place = document.createElement("p");
    const updated = document.createElement("p");
    const map = document.createElement("a");
    name.textContent = shop.store;
    item.textContent = `${shop.item}, $${price}, ${stock}`;
    place.textContent =
      `${shop.address}, ${shop.distance_miles} miles away`;
    const when = new Date(`${shop.updated_at}Z`);
    updated.textContent = `Updated ${when.toLocaleString()}`;
    map.textContent = `Map to ${shop.store}`;
    map.href = "https://www.google.com/maps/search/"
      + `?api=1&query=${shop.lat},${shop.lon}`;
    map.target = "_blank";
    row.append(name, item, place, updated, map);
    results.append(row);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  chrome.storage.local.set({
    lat: boxes.lat.value,
    lon: boxes.lon.value,
    radius_miles: boxes.radius_miles.value,
  });
  findShops("reload");
});

const locate = document.querySelector("#locate");
locate.addEventListener("click", () => {
  message.textContent = "Finding you...";
  navigator.geolocation.getCurrentPosition(
    (place) => {
      boxes.lat.value = place.coords.latitude.toFixed(4);
      boxes.lon.value = place.coords.longitude.toFixed(4);
      message.textContent = "Location filled in.";
    },
    () => {
      message.textContent =
        "Couldn't find you. Type your location.";
    },
    { timeout: 10000 },
  );
});

async function start() {
  const saved = await chrome.storage.local.get();
  for (const name in saved) {
    boxes[name].value = saved[name];
  }
  const title = await readPage().catch(() => "");
  if (!title) {
    message.textContent =
      "Page not supported. Type a product instead.";
    return;
  }
  boxes.q.value = title.slice(0, 300);
  if (form.checkValidity()) {
    findShops();
  } else {
    message.textContent = "Add your location to search.";
  }
}

start();