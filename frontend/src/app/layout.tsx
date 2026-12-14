import type { Metadata } from "next";

import { NotifyToast } from "@/components/NotifyToast";
import { Shell } from "@/components/Shell";
import { AuthProvider } from "@/lib/auth";

import "./globals.css";

export const metadata: Metadata = {
  title: "Starclinch Notify",
  description: "Admin-managed WhatsApp, Email, and Web Push notifications",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          <Shell>{children}</Shell>
          <NotifyToast />
        </AuthProvider>
      </body>
    </html>
  );
}
