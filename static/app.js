// Fills the page from the resume data and sets up the chat.

const MODES = {
  visitor: {
    heading: "Ask about this resume",
    system:
      "You answer questions about the person on this resume page. Always get facts from the tools. " +
      "If the tools do not have the answer, say so. Never invent experience or skills.",
    suggestions: ["What does this person do?", "What projects have they built?"],
  },
  recruiter: {
    heading: "Recruiter Mode",
    system:
      "You help a recruiter assess the candidate on this resume page. Always get facts from the tools. " +
      "When given a job description, call match_job, then list matches with evidence, list gaps honestly, " +
      "and suggest interview questions. A skill missing from the resume is unknown, not proof they lack it. " +
      "Never invent experience or skills.",
    suggestions: ["Summarize this candidate in three points", "What certifications do they hold?"],
  },
};

let recruiterMode = false;
let siteKey = "";

// Creates an element. Using textContent means resume text is never treated as HTML.
function make(tag, text, className) {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function makeLink(text, href) {
  const link = make("a", text);
  link.href = href;
  link.rel = "noopener";
  return link;
}

function makeList(lines, className) {
  const list = make("ul", "", className);
  list.append(...lines.map((line) => make("li", line)));
  return list;
}

function showResume(resume) {
  document.title = `${resume.name} | Resume`;
  for (const key of ["name", "headline", "summary"]) {
    document.getElementById(key).textContent = resume[key];
  }
  document.getElementById("initials").textContent = resume.name
    .split(" ")
    .map((word) => word[0])
    .join("");
  for (const stat of resume.stats) {
    const item = make("li");
    item.append(make("strong", stat.value), make("span", stat.label));
    document.getElementById("stats").append(item);
  }
  const { email, github } = resume.contact;
  document.getElementById("contact").append(
    makeLink(email, `mailto:${email}`),
    makeLink(github.replace("https://", ""), github),
  );
  for (const job of resume.experience) {
    const card = make("article", "", "card");
    card.append(
      make("h3", `${job.role}, ${job.company}`),
      make("p", `${job.start} to ${job.end}`, "dates"),
      makeList(job.highlights),
    );
    document.getElementById("experience").append(card);
  }
  for (const project of resume.projects) {
    const card = make("article", "", "card");
    card.append(
      make("h3", project.name),
      make("p", project.description),
      makeList(project.tech, "tags"),
      makeList(project.highlights),
    );
    if (project.link.startsWith("https://")) {
      card.append(makeLink("Visit project", project.link));
    }
    document.getElementById("projects").append(card);
  }
  for (const [group, skills] of Object.entries(resume.skills)) {
    const row = make("div", "", "card skill-group");
    row.append(make("h3", group), makeList(skills, "tags"));
    document.getElementById("skills").append(row);
  }
  for (const item of resume.education) {
    const card = make("li", "", "card");
    card.append(make("strong", item.certification));
    if (item.issued) card.append(make("span", item.issued, "dates"));
    document.getElementById("education").append(card);
  }
}

// The chat is rebuilt on each mode change so it starts with the new instructions.
function showChat() {
  const mode = recruiterMode ? MODES.recruiter : MODES.visitor;
  const chat = document.createElement("aiconnect-chat");
  chat.setAttribute("variant", "popup");
  chat.setAttribute("mcp", "/mcp");
  chat.setAttribute("heading", mode.heading);
  chat.setAttribute("system", mode.system);
  chat.setAttribute("suggestions", JSON.stringify(mode.suggestions));
  if (siteKey) chat.setAttribute("site-key", siteKey);
  document.getElementById("chat").replaceChildren(chat);
}

document.getElementById("mode").addEventListener("click", (event) => {
  recruiterMode = !recruiterMode;
  event.target.textContent = `Recruiter Mode: ${recruiterMode ? "on" : "off"}`;
  event.target.setAttribute("aria-pressed", recruiterMode);
  showChat();
});

async function start() {
  const [resume, config] = await Promise.all(
    ["/api/resume", "/api/config"].map((url) => fetch(url).then((response) => response.json())),
  );
  siteKey = config.siteKey;
  showResume(resume);
  showChat();
}

start();
