"use strict";

const $ = id => document.getElementById(id);
const form = $("config");
const colors = {VFR: "#59e385", MVFR: "#65aaff", IFR: "#ff6976", LIFR: "#e78aff"};
let state;

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

async function request(path, data) {
  const result = await fetch(path, data === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data),
  });
  const payload = await result.json();
  if (!result.ok) throw new Error(payload.error || "Request failed");
  return payload;
}

function populate(values) {
  for (const [key, value] of Object.entries(values)) {
    const input = form.elements.namedItem(key);
    input.value = input.tagName === "TEXTAREA" ? value.split(",").join("\n") : value;
  }
}

function renderBanks() {
  const search = $("search").value.trim().toUpperCase();
  const categories = {VFR: 0, MVFR: 0, IFR: 0, LIFR: 0};
  let total = 0;
  const cards = state.banks.map(bank => {
    const card = element("article", undefined, "bank");
    const head = element("header");
    head.append(element("h3", "Bank " + bank.name),
                element("p", "GPIO " + bank.gpio + " · " + bank.leds.length + " LEDs"));
    card.append(head);
    const list = element("ul");
    for (const led of bank.leds) {
      total++;
      if (Object.hasOwn(categories, led.category)) categories[led.category]++;
      if (!led.id.includes(search)) continue;
      const row = element("li", undefined, "led");
      const lamp = element("span", undefined, "lamp");
      const scaled = led.rgb.map(channel => Math.floor(channel * state.brightness / 100));
      lamp.style.setProperty("--pixel", "rgb(" + scaled.join(",") + ")");
      lamp.setAttribute("aria-hidden", "true");
      const label = state.config.METAR_MODE === "diagnostic" ?
        (led.rgb.some(Boolean) ? "Test active" : "Off") : led.category + (led.storm ? " · TS" : "");
      row.append(lamp, element("strong", led.id), element("small", led.pixel + " · " + label));
      list.append(row);
    }
    card.append(list.childElementCount ? list : element("p", bank.leds.length ? "No matches" : "Available"));
    return card;
  });
  $("banks").replaceChildren(...cards);
  $("categories").replaceChildren(...Object.entries(categories).map(([name, count]) => {
    const tile = element("div");
    tile.style.setProperty("--category", colors[name]);
    tile.append(element("strong", name), element("span", count));
    return tile;
  }));
  $("counts").textContent = Object.values(categories).reduce((sum, count) => sum + count, 0) + " / " + total;
}

async function update() {
  const next = await request("/api/state");
  if (!state) populate(next.config);
  state = next;
  $("mode").textContent = state.config.METAR_MODE === "diagnostic" ? "LED DIAGNOSTIC" :
    state.simulated ? "SIMULATED WEATHER" : "LIVE NOAA";
  $("notice").textContent = state.simulated ?
    "Virtual LEDs only. Conditions shown here are simulated." : "Live NOAA observations shown on virtual LEDs.";
  for (const key of ["controller", "internet", "version"]) $(key).textContent = state[key];
  $("last").textContent = state.last ? new Date(state.last * 1000).toLocaleTimeString() : "—";
  $("next").textContent = state.polling ? "Polling…" : state.next === null ? "—" : state.next + " s";
  $("power").textContent = state.brightness + "% effective brightness · ≤" + state.current + " mA modeled LEDs";
  $("logs").textContent = state.logs.join("\n") || "No recent poll errors.";
  $("scenario").value = state.scenario;
  renderBanks();
}

function feedback(text) { $("feedback").textContent = text; }

async function save(values) {
  await request("/api/config", values);
  await update();
  populate(state.config);
  feedback("Configuration saved.");
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  const values = {};
  for (const [key, value] of new FormData(form)) {
    const input = form.elements.namedItem(key);
    values[key] = input.tagName === "TEXTAREA" ? value.trim().replace(/\s*\r?\n\s*/g, ",") :
      input.type === "number" || input.hasAttribute("data-number") ? Number(value) : value;
  }
  try { await save(values); } catch (error) { feedback(error.message); }
});

async function action(value) {
  try { await request("/api/action", {action: value}); await update(); }
  catch (error) { $("notice").textContent = error.message; }
}

$("search").addEventListener("input", () => { if (state) renderBanks(); });
$("scenario").addEventListener("change", event => action(event.target.value));
for (const button of document.querySelectorAll("[data-action]")) {
  button.addEventListener("click", () => action(button.dataset.action));
}

function download(name, content) {
  const link = element("a");
  link.href = URL.createObjectURL(new Blob([content], {type: "text/plain"}));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

$("backup").addEventListener("click", () => {
  if (state) download("metar-configuration.json", JSON.stringify(state.config, null, 2) + "\n");
});
$("export").addEventListener("click", () => {
  if (!state) return;
  const settings = Object.entries(state.config).map(([key, value]) => key + " = " + JSON.stringify(value));
  download("settings.toml", [
    "# Fill in Wi-Fi settings privately. Review the mode before installing.",
    'METAR_WIFI_SSID = ""', 'METAR_WIFI_PASSWORD = ""', ...settings, "",
  ].join("\n"));
});
$("restore").addEventListener("click", () => $("file").click());
$("file").addEventListener("change", async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    if (file.size > 8192) throw new Error("Configuration backup is too large.");
    await save(JSON.parse(await file.text()));
  } catch (error) { feedback(error.message); }
  finally { event.target.value = ""; }
});

async function refresh() {
  try { await update(); }
  catch { $("notice").textContent = "Local simulator unavailable. Start it and reload this page."; }
  finally { setTimeout(refresh, 1000); }
}

refresh();
