const form = document.querySelector('#search-form');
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

async function findShops() {
    const search = new URLSearchParams(new FormData(form));
    results.replaceChildren();
    message.textContent = "Looking...";
    const answer = await fetch(
        `${server}/api/search?${search}`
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
}

form.addEventListener("submit", (event) => {
    event.preventDefault();
    findShops();
});

async function start() {
    const title = await readPage().catch(() => "");
    if (!title) {
        message.textContent = "Page not supported. Type a product instead.";
    }
    boxes.q.value = title.slice(0, 300);
}

start();