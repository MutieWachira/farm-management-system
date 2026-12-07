import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import packageJson from "../package.json";
import AppHelp from "@/src/components/app-help";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "AgriCore | Farm management, in a better rhythm",
  description:
    "Bring your fields, crops, livestock, and farm finances together with AgriCore.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        {children}
        <AppHelp />
        <footer className="mt-auto border-t border-gray-200 px-4 py-3 text-center text-xs text-gray-500">
          AgriCore v{packageJson.version}
        </footer>
      </body>
    </html>
  );
}
