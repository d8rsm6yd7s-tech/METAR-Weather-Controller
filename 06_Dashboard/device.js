"use strict";

(() => {
  const connect = document.getElementById("device-connect");
  const disconnect = document.getElementById("device-disconnect");
  const status = document.getElementById("device-status");
  let port;
  let reader;

  function show(line) {
    if (!line.startsWith("METAR_STATUS ")) return;
    let message;
    try { message = JSON.parse(line.slice(13)); }
    catch { return; }
    if (!message || typeof message.version !== "string" ||
        !["live", "demo", "diagnostic"].includes(message.mode) ||
        typeof message.wifi !== "boolean" ||
        ![message.configured, message.received].every(value =>
          Number.isInteger(value) && value >= 0 && value <= 50)) return;
    status.textContent = [
      "Physical firmware " + message.version,
      message.mode.toUpperCase(),
      message.mode === "live" ? (message.wifi ? "Wi-Fi connected" : "Wi-Fi disconnected") : "Wi-Fi unused",
      message.received + " observations / " + message.configured + " configured",
      Number.isInteger(message.next_in) ? "Next poll in " + message.next_in + " s at last update" : null,
    ].filter(Boolean).join(" · ");
  }

  if (!navigator.serial) {
    connect.disabled = true;
    status.textContent = "USB monitoring is unavailable in this browser. Use the USB serial console.";
    return;
  }

  connect.addEventListener("click", async () => {
    connect.disabled = true;
    let opened = false;
    try {
      port = await navigator.serial.requestPort();
      await port.open({baudRate: 115200});
      opened = true;
      reader = port.readable.getReader();
      disconnect.disabled = false;
      status.textContent = "USB open. Reset the controller or wait for a poll to receive status.";
      const decoder = new TextDecoder();
      let pending = "";
      while (true) {
        const {value, done} = await reader.read();
        if (done) break;
        pending += decoder.decode(value, {stream: true});
        const lines = pending.split("\n");
        pending = lines.pop();
        for (const line of lines) show(line.trim());
        if (pending.length > 4096) pending = "";
      }
      status.textContent = "Physical controller disconnected.";
    } catch {
      status.textContent = "USB monitoring ended. Check the cable and close other serial editors before reconnecting.";
    } finally {
      if (reader) reader.releaseLock();
      if (opened) {
        try { await port.close(); } catch { /* Device has already disconnected. */ }
      }
      reader = undefined;
      port = undefined;
      connect.disabled = false;
      disconnect.disabled = true;
    }
  });

  disconnect.addEventListener("click", async () => {
    disconnect.disabled = true;
    if (reader) {
      try { await reader.cancel(); } catch { /* Device has already disconnected. */ }
    }
  });
})();
