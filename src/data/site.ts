export const person = {
  name: "Usman Khan",
  email: "mgsukhan@gmail.com",
  github: "https://github.com/indkhan",
  linkedin: "https://www.linkedin.com/in/indkhan",
};

/** One suitcase each. `id` matches the model in public/world. */
export const places = [
  {
    id: "mughalsarai",
    name: "Mughalsarai",
    where: "India, until I was 4",
    hello: "नमस्ते",
    lang: "hi",
    text: "Born in a town built around one of India’s busiest railway junctions. It has since been renamed Pandit Deen Dayal Upadhyaya Nagar.",
  },
  {
    id: "tripoli",
    name: "Tripoli",
    where: "Libya, ages 5 and 6",
    hello: "مرحبا",
    lang: "ar",
    text: "The first move. A new continent, a new language and the Mediterranean, all before I turned seven.",
  },
  {
    id: "delhi",
    name: "Delhi",
    where: "India again, age 7",
    hello: "फिर मिले",
    lang: "hi",
    text: "Back to India, but to a very different one. A short stop before the long one.",
  },
  {
    id: "jazan",
    name: "Jazan",
    where: "Saudi Arabia, end of 2013 to 2024",
    hello: "السلام عليكم",
    lang: "ar",
    text: "More than ten years between the Red Sea and the mountains, longer than anywhere else. This is where I started building things, as a teenager. My first machine learning projects are from here.",
  },
  {
    id: "saarbruecken",
    name: "Saarbrücken",
    where: "Germany, since 2024",
    hello: "Hallo",
    lang: "de",
    text: "Computer Science at Saarland University. I came to study, and in the first semester I walked into a hackathon.",
  },
] as const;

export const hackathons = [
  {
    place: "1st",
    project: "Klebl AI",
    event: "Mittelstand Hackathon, Challenge 1",
    date: "January 2025",
    text: "Reads 2D construction drawings and pulls out structured data. Reported extraction time went from 10 minutes to under one.",
    photo: "/photos/mittelstand2.webp",
    alt: "Usman and two teammates standing together at the Mittelstand Hackathon",
    size: [734, 1100],
    repo: "https://github.com/indkhan/Klebl",
  },
  {
    place: "3rd",
    project: "UdS Operator",
    event: "{Tech: Europe} AI Hackathon, Munich",
    date: "March 2025",
    text: "A desktop assistant that browses, runs code and works through tasks with tools.",
    photo: "/photos/munichhack.webp",
    alt: "Usman and a teammate turning to the camera from their desks in Munich",
    size: [1041, 791],
    repo: "https://github.com/indkhan/MHack",
  },
  {
    place: "3rd",
    project: "Voice Oasis",
    event: "START HACK 2025, Helbling track, 19 teams",
    date: "March 2025",
    text: "A voice assistant that recognises who is speaking and remembers the conversation.",
    photo: "/photos/start_hack2.webp",
    alt: "Usman and three teammates in front of the START HACK wall",
    size: [826, 1100],
    repo: "https://github.com/indkhan/Voice_Oasis",
  },
  {
    place: "2nd",
    project: "SwissInsight",
    event: "SwissHacks, Zurich",
    date: "April 2025",
    text: "Ask questions about Swiss startup data in plain language, answered from a knowledge graph.",
    photo: "/photos/swisshacks2.webp",
    alt: "The four-person SwissHacks team joking around for a photo",
    size: [1100, 733],
    repo: "https://github.com/indkhan/innosuisse-startupticker",
  },
  {
    place: "2nd",
    project: "DreamTransport",
    event: "Servus AI Summer Hackathon",
    date: "August 2025",
    text: "Finds better places for bus stops and hubs using passenger numbers and graph analysis.",
    photo: "/photos/dream_transport.webp",
    alt: "The bus network map of Neumarkt that DreamTransport set out to improve",
    size: [400, 566],
    repo: "https://github.com/indkhan/DreamTransport",
  },
] as const;

/** Months are counted from October 2024, when the degree started. */
/** Employment only, newest first. `clip` matches a file in public/work. */
export const jobs = [
  {
    company: "Cyvalent",
    role: "Software & AI Engineer",
    kind: "Working student",
    dates: "Jul 2026 to now",
    clip: "cyvalent",
    color: "#1f7d88",
    result:
      "First employee. I work on everything from threat management to the AI agents that run it.",
    what: "The product handles cybersecurity compliance. My work is full-stack but mostly AI: threat management, evidence review, customer onboarding and the agents behind them.",
    points: [
      "Own threat management end to end: incoming threat-feed entries are matched against each customer's assets.",
      "Built citation-backed evidence review for NIS2, DORA and ISO 27001. It reads websites and files, extracts evidence and sends findings to a person.",
      "Work on the in-house agent runtime: recurring schedules and event triggers that start AI tasks.",
      "Built onboarding from scratch, including inventory intake. Customers now go from nothing to fully set up in about 30 minutes.",
    ],
    stack: "Next.js, TypeScript, PostgreSQL",
  },
  {
    company: "PersonalClientCare",
    role: "Full-Stack Engineer",
    kind: "Working student",
    dates: "Sep 2025 to Jun 2026",
    clip: "personalclientcare",
    color: "#a63f4e",
    result:
      "Full-stack, from the AI agents to the app, working directly with the co-founder.",
    what: "Software that takes paperwork off professional legal guardians: agents that run on a schedule or when something happens, documents that get sorted and summarised, and receipts matched to bank transfers.",
    points: [
      "Replaced manual bookkeeping with a workflow that matches photographed receipts to bank transfers.",
      "Handled the awkward cases: transfers that arrive after the receipt, and photos that are barely readable.",
      "Built scheduled and event-triggered AI tasks from scratch, with dynamic tool calls and plain-language setup.",
      "Added document tagging, classification, summaries and extraction.",
      "Built parts of the product across the application and its Flutter interface.",
    ],
    stack: "Flutter, AI agents, automation",
  },
  {
    company: "LeadLane",
    role: "Founding Engineer",
    kind: "Working student",
    dates: "Jul to Aug 2025",
    clip: "leadlane",
    color: "#e8952f",
    result:
      "From prototype to working product in two months, with the founding team.",
    what: "LeadLane ran B2B sales outreach for other companies. In the middle of a call, finding one small detail, like the specs of a specific part, went from about 5 minutes to 5 to 10 seconds.",
    points: [
      "Connected prospect research, lead qualification and outbound drafts grounded in that research.",
      "Integrated Llama, Mistral and Cohere Command R+ behind a low-latency retrieval pipeline.",
    ],
    stack: "Retrieval, LLMs, React",
  },
] as const;

/** Usman's own company. Kept out of `jobs` so it never reads as one. */
export const startup = {
  company: "MonkeyMind",
  role: "Co-founder & CTO",
  dates: "Oct 2025 to Jun 2026",
  clip: "monkeymind",
  result:
    "Monkey AI is the friend in the group chat who actually gets everyone to meet.",
  what: "A social app for making plans and staying close to your friends. I led the development of its AI.",
  points: [
    "It checked connected calendars to find a time for two people or a whole group, and told friends when they were roughly 2 to 4 km apart.",
    "Built catch-ups that summarise long group chats and recap what you missed.",
    "Built calls: talk to Monkey AI about your day and, if you allow it, share an update with close friends.",
    "Spoke with European providers hosting open-weight models to weigh quality and GDPR against commercial APIs.",
  ],
  stack: "Product, AI, partnerships",
} as const;

/** Shown on the monitor, in this order. `glow` lights the room until the footage takes over. */
export const projects = [
  {
    id: "moneo",
    name: "Moneo",
    line: "All your money in one app, on your own computer. It changes when you ask.",
    text: "Bank sync, investments, bills and debts in one place, with no server and no account. Tell it “make it dark” or “put my goals first” and the app rebuilds itself. Agents get read-only SQL, and every write waits for your approval.",
    facts: "TypeScript, MCP server, Windows, macOS and Linux",
    links: [
      ["Try it", "https://indkhan.github.io/Moneo/"],
      ["Code", "https://github.com/indkhan/Moneo"],
    ],
    glow: "#c6f135",
    video: "/media/moneo.mp4",
    poster: "/media/moneo.webp",
  },
  {
    id: "ct3code",
    name: "CT3 Code",
    line: "Coding agents on your laptop and in the cloud, in one chat.",
    text: "My unofficial fork of T3 Code. It adds native cloud agents: start a task at your desk, hand it to Claude Code, Codex or Antigravity in the cloud with your uncommitted edits, then pull the branch back.",
    facts: "TypeScript, desktop, web and remote",
    links: [
      ["Website", "https://indkhan.github.io/ct3code/"],
      ["Code", "https://github.com/indkhan/ct3code"],
    ],
    glow: "#3d6bff",
    video: "/media/ct3code.mp4",
    poster: "/media/ct3code.webp",
  },
  {
    id: "alongra",
    name: "Alongra",
    line: "An AI coworker you never have to brief.",
    text: "It sits on top of Windows, sees what you are working on and offers to take it off your hands. Agents do the work in their own environments, including full Windows ones. Nothing is handed over until you say so.",
    facts: "Electron, Rust, multi-agent orchestration",
    links: [["Code", "https://github.com/indkhan/alongra"]],
    glow: "#ff8a3c",
    video: "/media/alongra.mp4",
    poster: "/media/alongra.webp",
  },
  {
    id: "baremetal",
    name: "Baremetal Inference",
    line: "A 35B model on a 6 GB laptop GPU.",
    text: "A skill for coding agents that benchmarks a model on your hardware and keeps optimising. On my RTX 3050 laptop with 16 GB of RAM it reached 20.7 tokens per second on prose at 60K context, and 29.5 on average over a 20-tool suite.",
    facts: "Python, llama.cpp, quantization",
    links: [
      ["Code and report", "https://github.com/indkhan/baremetal-inference"],
    ],
    glow: "#ffe9d6",
    video: "/media/baremetal.mp4",
    poster: "/media/baremetal.webp",
  },
  {
    id: "lean",
    name: "LeanInference",
    line: "Small models, trained to do one job properly.",
    text: "Three case studies on synthetic benchmarks. A 2B model with LoRA learned tool calling, a 0.8B model learned document extraction, and embeddings with logistic regression sort support tickets in 20 ms on a CPU.",
    facts: "LoRA, QLoRA, Qwen, MiniLM",
    links: [["Code and results", "https://github.com/indkhan/LeanInference"]],
    glow: "#8f7bff",
    video: null,
    poster: "/media/lean.webp",
  },
  {
    id: "fieldnote",
    name: "Fieldnote",
    line: "Talk to people. Build what they need.",
    text: "A desktop notebook for interviews. Bring your questions, record the conversation, then hand everything to Claude Code or Codex with one message. No account, and it all stays on your computer.",
    facts: "Tauri, Rust, TypeScript, SQLite",
    links: [
      ["Website", "https://indkhan.github.io/Fieldnote/"],
      ["Code", "https://github.com/indkhan/Fieldnote"],
    ],
    glow: "#5ad19a",
    video: "/media/fieldnote.mp4",
    poster: "/media/fieldnote.webp",
  },
] as const;

export const more = [
  [
    "UniPirate",
    "Helps international students find out if they can apply to German public universities, with sources.",
    "https://unipirate.vercel.app",
  ],
  [
    "Ownkit",
    "A free desktop toolbox for squeezing videos, merging PDFs and other small file jobs. Works offline.",
    "https://indkhan.github.io/allrandom/",
  ],
  [
    "Nox",
    "A Notion assistant that runs on the Codex login you already have. Shows its plan before it edits.",
    "https://github.com/indkhan/Nox",
  ],
  [
    "MoneoBench",
    "An open benchmark for AI agents doing personal finance, with 236 scenarios and synthetic people.",
    "https://github.com/indkhan/MoneoBench",
  ],
  [
    "Moneo Voice Lab",
    "Research on talking to an assistant you can interrupt, using open speech models on local hardware.",
    "https://github.com/indkhan/moneo-voice-lab",
  ],
  [
    "WorldSim",
    "Eight countries, sixteen weeks, one shipping disruption. See who absorbs the cost.",
    "https://worldsim-swart.vercel.app",
  ],
  [
    "TradeFlow AI",
    "Agent-run escrow for trade finance on the XRP Ledger. Built with a team at SwissHacks 2026.",
    "https://github.com/indkhan/go_on_or_give_up",
  ],
  [
    "Vehicle Requirements AI",
    "Turns customer feedback into ranked vehicle proposals, each linked to its evidence.",
    "https://github.com/indkhan/vehicle-requirements-ai",
  ],
] as const;

export const toolkit = [
  [
    "Build with",
    "TypeScript, Python, React, Next.js, Node.js, Flutter, Rust with Tauri, PostgreSQL, SQLite, Docker",
  ],
  [
    "Applied AI",
    "Multi-agent orchestration, MCP, tool calling, RAG, structured extraction, evaluation, LoRA and QLoRA, quantization, local inference, streaming speech",
  ],
  ["Speak", "Hindi and Urdu (native), English (C1), German (B1), Arabic (A2)"],
] as const;
