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

async function start() {
    const title = await readPage().catch(() => "");
    if (!title) {
        message.textContent = "Page not supported. Type a product instead.";
    }
    boxes.q.value = title.slice(0, 300);
}

start();