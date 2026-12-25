/**
 * Who makes Native VM and how to reach them. Mirrors `APP` in the desktop app's
 * core/about.py, which is what the About dialog shows.
 */
export const site = {
  name: "Native VM",
  url: "https://nativevm.com",
  tagline: "Your own servers, run from your desk.",
  description:
    "Native VM is a desktop app for macOS, Windows and Linux that sets up your Ubuntu or Debian server, deploys your apps from Git with one click, adds the databases they need, and keeps it all running. Your credentials never leave your computer.",
  creator: "Md Tauhid",
  since: 2026,
  contact: {
    email: "toolxbd.info@gmail.com",
    phone: "(+88) 01567944202",
    phoneHref: "tel:+8801567944202",
    address: "Gulshan 1, Dhaka, Bangladesh",
  },
  /**
   * Native VM accounts live on toolxbd.com. The app makes one in its own window, and opens
   * the dashboard to upgrade.
   */
  account: {
    register: "https://www.toolxbd.com/register",
    upgrade: "https://www.toolxbd.com/dashboard",
  },
  /** What making an account agrees to: the pages the app's own form links to. */
  legal: {
    terms: "https://www.toolxbd.com/terms-and-conditions",
    privacy: "https://www.toolxbd.com/privacy-policy",
    refunds: "https://www.toolxbd.com/refund-policy",
  },
} as const;

export const mainNav = [
  { label: "Features", href: "/#features" },
  { label: "How it works", href: "/#how-it-works" },
  { label: "Security", href: "/#security" },
  { label: "Pricing", href: "/#pricing" },
  { label: "Docs", href: "/docs" },
] as const;
