const url = "/api/inventory";
const keyForm = document.querySelector("#key-form");
const key = document.querySelector("#key");
const message = document.querySelector("#message");
const shop = document.querySelector("#shop");
const shelf = document.querySelector("#shelf");

async function ask(method, address, item) {
  const answer = await fetch(address, {
    method: method,
    headers: {
      "X-Store-Key": key.value,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(item),
  }).catch(() => {
    throw new Error("LocalLens isn't answering right now.");
  });
  if (answer.ok) return answer.json();
  if (answer.status === 401) {
    throw new Error("That key doesn't open a shop.");
  }
  throw new Error("That didn't work. Check it and try again.");
}

async function attempt(action) {
  try {
    message.textContent = await action();
  } catch (error) {
    message.textContent = error.message;
  }
}

async function showShelf() {
  const items = await ask("GET", url);
  shelf.replaceChildren();
  for (const item of items) {
    const row = shelf.insertRow();
    const price = (item.price_cents / 100).toFixed(2);
    row.insertCell().textContent = item.name;
    row.insertCell().textContent = `$${price}`;
    row.insertCell().textContent = item.quantity;
    row.insertCell().append(
      button("Change", item, change),
      button("Remove", item, remove),
    );
  }
  shop.hidden = false;
  return `Items on your shelf: ${items.length}`;
}

keyForm.addEventListener("submit", (event) => {
  event.preventDefault();
  attempt(showShelf);
});

const itemForm = document.querySelector("#item-form");

itemForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const data = new FormData(itemForm);
  const item = {
    name: data.get("name"),
    price_cents: Math.round(data.get("price") * 100),
    quantity: Number(data.get("quantity")),
  };
  attempt(async () => {
    if (changing) {
      await ask("PUT", `${url}/${changing}`, item);
    } else {
      await ask("POST", url, item);
    }
    itemForm.reset();
    await showShelf();
    return `Saved ${item.name}.`;
  });
});

const title = document.querySelector("#title");
let changing = null;

function button(label, item, action) {
  const made = document.createElement("button");
  made.type = "button";
  made.textContent = label;
  made.ariaLabel = `${label} ${item.name}`;
  made.addEventListener("click", () => action(item));
  return made;
}

function change(item) {
  const price = (item.price_cents / 100).toFixed(2);
  changing = item.id;
  title.textContent = `Change ${item.name}`;
  itemForm.elements.name.value = item.name;
  itemForm.elements.price.value = price;
  itemForm.elements.quantity.value = item.quantity;
  itemForm.elements.name.focus();
}

function remove(item) {
  if (!confirm(`Remove ${item.name}?`)) return;
  attempt(async () => {
    await ask("DELETE", `${url}/${item.id}`);
    if (changing === item.id) itemForm.reset();
    await showShelf();
    return `Removed ${item.name}.`;
  });
}

itemForm.addEventListener("reset", () => {
  changing = null;
  title.textContent = "Add an item";
});