import type { StaticImageData } from "next/image";

import appDeploying from "@/assets/screenshots/app-deploying.png";
import appDeploys from "@/assets/screenshots/app-deploys.png";
import appOverview from "@/assets/screenshots/app-overview.png";
import apps from "@/assets/screenshots/apps.png";
import cleanup from "@/assets/screenshots/cleanup.png";
import cron from "@/assets/screenshots/cron.png";
import database from "@/assets/screenshots/database.png";
import databases from "@/assets/screenshots/databases.png";
import domains from "@/assets/screenshots/domains.png";
import launcher from "@/assets/screenshots/launcher.png";
import newApp from "@/assets/screenshots/new-app.png";
import overview from "@/assets/screenshots/overview.png";
import services from "@/assets/screenshots/services.png";
import signIn from "@/assets/screenshots/sign-in.png";
import ssl from "@/assets/screenshots/ssl.png";

/**
 * Screenshots of the real app, drawn offscreen over its test rig's sample server
 * (kestrel-prod-01). Each has the window title the app would show.
 */
export type Screen = { image: StaticImageData; alt: string; title: string };

export const screens = {
  overview: {
    image: overview,
    title: "kestrel-prod-01 · Overview",
    alt: "Native VM's server overview: an app that needs a restart, a certificate that expires in six days, live CPU, memory, disk and network meters, the apps with what each is using and a Deploy button, and recent activity.",
  },
  apps: {
    image: apps,
    title: "kestrel-prod-01 · Apps",
    alt: "The Apps page listing four apps with their runtime, domain, certificate, status, CPU and memory, last deploy and where each listens, and a Deploy button on every row.",
  },
  appOverview: {
    image: appOverview,
    title: "kestrel-api · Overview",
    alt: "An app's page showing how it connects, from domain and SSL through nginx and its systemd service to its code, with the CPU and memory it uses, its latest deploy and live log output.",
  },
  appDeploys: {
    image: appDeploys,
    title: "kestrel-api · Deploys",
    alt: "An app's Deploys tab with its repository and release history, each older release offering Roll back.",
  },
  appDeploying: {
    image: appDeploying,
    title: "kestrel-api · Deploying",
    alt: "A deploy in progress: the newest commit on main is fetched, three commits ahead of the running release, the release is prepared, Install and build is running, and its output streams beside the steps.",
  },
  newApp: {
    image: newApp,
    title: "New app",
    alt: "The New app wizard's second of five steps, Where is your code: a Git repository, or a local folder or starter, then the repository's address, its branch and a Private repository switch.",
  },
  databases: {
    image: databases,
    title: "kestrel-prod-01 · Databases",
    alt: "The Databases page: a PostgreSQL, a MongoDB and a Redis database, each running, with its size, memory, last backup and a switch that opens it to this computer.",
  },
  database: {
    image: database,
    title: "kestrel_db · Database",
    alt: "A PostgreSQL database's page: its size, memory, connections and last backup, how an app on the server connects to it, its address from this computer, and its backups.",
  },
  domains: {
    image: domains,
    title: "kestrel-prod-01 · Domains",
    alt: "The Domains page: each domain with its app, whether its DNS points at this server, and its HTTPS status.",
  },
  ssl: {
    image: ssl,
    title: "kestrel-prod-01 · SSL",
    alt: "The SSL certificates page: two valid certificates, one needing attention, each with days left and a Renew now button.",
  },
  services: {
    image: services,
    title: "kestrel-prod-01 · Services",
    alt: "The Services page: each app's systemd service with its CPU and memory, and buttons to deploy, restart, stop and edit it, then every running or failed service on the server.",
  },
  cron: {
    image: cron,
    title: "kestrel-prod-01 · Cron jobs",
    alt: "The Cron jobs page: four jobs with their schedule in words, who they run as, and their next run.",
  },
  cleanup: {
    image: cleanup,
    title: "kestrel-prod-01 · Disk cleanup",
    alt: "The Disk cleanup page: 4.9 GB can be freed. Downloads and build caches, 1.9 GB of it, are ticked as safe to clear; old system logs and older releases are listed apart, unticked.",
  },
  launcher: {
    image: launcher,
    title: "Servers",
    alt: "The Servers window: saved servers grouped by client or project, with Credentials, Import from SSH config and Connect a server.",
  },
  signIn: {
    image: signIn,
    title: "Native VM",
    alt: "Native VM's account window: a Sign in tab and a Create an account tab, and a Sign in later button that opens the app without an account.",
  },
} satisfies Record<string, Screen>;

export type ScreenName = keyof typeof screens;
