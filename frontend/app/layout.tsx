import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Cyber Resilience Digital Twin Agent",
  description: "AI-powered digital twin for cyber resilience analysis",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
