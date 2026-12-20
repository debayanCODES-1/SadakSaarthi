import type { Metadata } from "next";
import "./globals.css";
import PwaRegister from "./PwaRegister";

export const metadata: Metadata = {
  title: "RakshaDrive | Road Safety Console",
  description: "Predict. Prevent. Respond.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body><PwaRegister /><div className="simulated-banner">SIMULATED DEMO — read-only telemetry; no vehicle control or real emergency dispatch</div>{children}</body>
    </html>
  );
}
