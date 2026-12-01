"use strict";
const element = id => document.getElementById(id);
const live = location.pathname === "/demo" || location.pathname === "/demo/";
const all = element("all"), first = element("first"), next = element("next");
let offset = null;
let page = 0;
let oldBusy = false, newBusy = false;
element("mode").textContent = live
  ? "Live mode: each button calls the running Python API."
  : "GitHub preview: each button loads a saved response from the Python API. No live server is running here.";

async function load(path, fixture) {
  const response = await fetch(live ? path : "responses/" + fixture);
  if (!response.ok) throw Error("HTTP " + response.status);
  return response.json();
}

function showList(id, slots) {
  element(id).replaceChildren(...slots.map(slot => {
    const item = document.createElement("li");
    item.textContent = slot.id + " · " + slot.starts_at.slice(11, 16) + " UTC";
    return item;
  }));
}

async function getAll() {
  if (oldBusy) return;
  oldBusy = true;
  all.disabled = true;
  try {
    const slots = await load("/slots", "all.json");
    showList("old-list", slots);
    element("old-status").textContent = slots.length + " slots in this response.";
  } catch {
    element("old-status").textContent = "Couldn’t load the list. Try again.";
  } finally {
    oldBusy = false;
    all.disabled = false;
  }
}

async function getPage(start, number) {
  if (newBusy) return;
  newBusy = true;
  first.disabled = next.disabled = true;
  const path = "/v2/slots?limit=3&offset=" + start;
  try {
    const response = await load(path, "page-" + start + ".json");
    showList("new-list", response.items);
    offset = response.next_offset;
    page = number;
    element("request").textContent = "GET " + path;
    element("new-status").textContent = "Page " + page + ": " + response.items.length +
      (response.items.length === 1 ? " slot" : " slots") + " in this response." +
      (offset === null ? " End of list." : "");
  } catch {
    element("new-status").textContent = "Couldn’t load the page. Try again.";
  } finally {
    newBusy = false;
    first.disabled = false;
    next.disabled = offset === null;
  }
}

all.addEventListener("click", getAll);
first.addEventListener("click", () => getPage(0, 1));
next.addEventListener("click", () => { if (offset !== null) getPage(offset, page + 1); });
