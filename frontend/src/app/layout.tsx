import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI CareerPilot | Your next career move",
  description: "Analyze your CV, discover matching roles, and prepare for interviews."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
