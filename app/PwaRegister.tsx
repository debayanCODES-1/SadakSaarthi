"use client";

import { useEffect } from "react";

export default function PwaRegister() {
  useEffect(() => {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").then((registration) => {
        window.addEventListener("online", () => {
          registration.active?.postMessage("flush-telemetry");
        });
      }).catch((error: unknown) => {
        console.error("Service worker registration failed", error);
      });
    }
  }, []);

  return null;
}
