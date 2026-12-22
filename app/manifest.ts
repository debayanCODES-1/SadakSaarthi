import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "RakshaDrive Rider",
    short_name: "RakshaDrive",
    description: "Read-only vehicle health demo",
    start_url: "/",
    display: "standalone",
    background_color: "#f5f7f2",
    theme_color: "#12372f",
    icons: [{ src: "/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any" }],
  };
}
