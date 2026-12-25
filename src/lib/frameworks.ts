/**
 * The New app wizard's grid (ui/dialogs/framework.py): its frameworks, and the databases in
 * its last row, in the app's own words.
 *
 * The app's tiles carry each maker's logo. The site shows none: some of those makers want to
 * be asked before their logo is used to advertise. Each has a badge of ours instead, a colour
 * with a monogram or a Lucide glyph.
 */
export type Badge = {
  key: string;
  label: string;
  colour: string;
  /** A monogram, or the name of a Lucide icon. */
  monogram?: string;
  icon?: "zap" | "flask-conical" | "hexagon" | "file-code" | "leaf" | "code-xml";
};

export type Framework = Badge & { runtime: string; summary: string };

export type Database = Badge & { summary: string };

export const frameworks: Framework[] = [
  {
    key: "django",
    label: "Django",
    runtime: "Python",
    summary: "Full-stack web framework, served by gunicorn",
    colour: "#0c4b33",
    monogram: "dj",
  },
  {
    key: "fastapi",
    label: "FastAPI",
    runtime: "Python",
    summary: "Fast APIs with automatic docs, served by uvicorn",
    colour: "#009688",
    icon: "zap",
  },
  {
    key: "flask",
    label: "Flask",
    runtime: "Python",
    summary: "A small web framework, served by gunicorn",
    colour: "#201e1d",
    icon: "flask-conical",
  },
  {
    key: "go",
    label: "Go",
    runtime: "Linux binary",
    summary: "A binary you built for Linux, run as it is: no Go on the server",
    colour: "#00add8",
    monogram: "go",
  },
  {
    key: "rust",
    label: "Rust",
    runtime: "Linux binary",
    summary: "A binary you built for Linux, run as it is: no Rust on the server",
    colour: "#b7410e",
    monogram: "rs",
  },
  {
    key: "aspnetcore",
    label: "ASP.NET Core",
    runtime: ".NET",
    summary: "C# web apps: your project, your dotnet publish output, or a hello world",
    colour: "#512bd4",
    monogram: "net",
  },
  {
    key: "spring-boot",
    label: "Spring Boot",
    runtime: "Java",
    summary: "Java web apps: your jar, your Maven or Gradle project, or a hello world",
    colour: "#6db33f",
    icon: "leaf",
  },
  {
    key: "express",
    label: "Express",
    runtime: "Node.js",
    summary: "Minimal, flexible web server for Node.js",
    colour: "#605d5d",
    monogram: "ex",
  },
  {
    key: "nextjs",
    label: "Next.js",
    runtime: "Node.js",
    summary: "React framework for sites and web apps, served by next start",
    colour: "#000000",
    monogram: "N",
  },
  {
    key: "node",
    label: "Node.js",
    runtime: "Node.js",
    summary: "Any JavaScript or TypeScript app, run by its own start script",
    colour: "#5fa04e",
    icon: "hexagon",
  },
  {
    key: "static",
    label: "Static site",
    runtime: "Node.js",
    summary: "Plain files, or a front end's build: React, Vue, Angular, Svelte",
    colour: "#e34f26",
    icon: "file-code",
  },
  {
    key: "openclaw",
    label: "OpenClaw",
    runtime: "Node.js",
    summary: "Your own AI assistant: its Gateway and Control UI, installed from npm",
    colour: "#e0443e",
    monogram: "oc",
  },
  {
    key: "other",
    label: "Other",
    runtime: "Any",
    summary: "Any other app. Its start command is yours to set.",
    colour: "transparent",
    icon: "code-xml",
  },
];

export const databases: Database[] = [
  {
    key: "postgresql",
    label: "PostgreSQL",
    summary: "Data in tables, asked for in SQL. Private to this server.",
    colour: "#336791",
    monogram: "pg",
  },
  {
    key: "mongodb",
    label: "MongoDB",
    summary: "Data as documents, shaped like JSON. Private to this server.",
    colour: "#00684a",
    monogram: "mg",
  },
  {
    key: "redis",
    label: "Redis",
    summary: "A cache, sessions or a queue of jobs, in memory. Private to this server.",
    colour: "#c6302b",
    monogram: "rd",
  },
];
