// Builds the Word copy of the resume. Keep the wording in step with
// resume.template.html. One column, no tables, no Heading styles: it has to
// stay easy to edit in Word or Google Docs and easy for a parser to read.
//
//   node tools/resume-docx.js "/path/Jovie Valenzuela Resume.docx" "(555) 555-0100" "Town, State"
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, ExternalHyperlink, AlignmentType,
  BorderStyle, LevelFormat, TabStopType,
} = require("docx");

const [out, phone, location] = process.argv.slice(2);
if (!out) throw new Error("usage: node resume-docx.js <out.docx> [phone] [location]");

const NAVY = "0E2340", SLATE = "52607A", INK = "141A24", RULE = "C9D1DC";
const FONT = "Calibri";
const MARGIN = 864;                 // 0.6 inch
const TEXT_WIDTH = 12240 - 2 * MARGIN;

const run = (text, o = {}) =>
  new TextRun({ text, font: FONT, size: o.size || 21, bold: o.bold, color: o.color || INK });
const link = (text, url, o = {}) =>
  new ExternalHyperlink({ link: url, children: [run(text, o)] });
const sep = () => run("   |   ", { color: RULE });

const sectionTitle = (text) =>
  new Paragraph({
    spacing: { before: 170, after: 50 },
    keepNext: true,
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: RULE, space: 3 } },
    children: [run(text, { bold: true, size: 24, color: NAVY })],
  });

const jobHead = (title, when, before = 110) =>
  new Paragraph({
    spacing: { before, after: 0 },
    keepNext: true,
    tabStops: [{ type: TabStopType.RIGHT, position: TEXT_WIDTH }],
    children: [run(title, { bold: true, size: 22 }), run("\t" + when, { color: SLATE, size: 20 })],
  });

const org = (text) =>
  new Paragraph({ spacing: { before: 0, after: 30 }, keepNext: true, children: [run(text, { color: SLATE })] });

const bullet = (parts) =>
  new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { before: 0, after: 16 },
    children: parts.map((p) => (typeof p === "string" ? run(p) : run(p.b, { bold: true }))),
  });

const contactLine1 = [
  link("joviearia@gmail.com", "mailto:joviearia@gmail.com"),
  ...(phone ? [sep(), run(phone)] : []),
  ...(location ? [sep(), run(location)] : []),
];
const contactLine2 = [
  link("linkedin.com/in/jovie-valenzuela-a6b986391", "https://www.linkedin.com/in/jovie-valenzuela-a6b986391"),
  sep(),
  link("jovievalenzuela.com", "https://jovievalenzuela.com"),
];

const children = [
  new Paragraph({ spacing: { after: 0 }, children: [run("Jovie Valenzuela", { bold: true, size: 56, color: NAVY })] }),
  new Paragraph({
    spacing: { before: 20, after: 0 },
    children: [run("Summer 2027 internship: game day operations, fan experience, marketing, partnerships", { bold: true, size: 23, color: NAVY })],
  }),
  new Paragraph({
    spacing: { before: 20, after: 40 },
    children: [run("Available May through August 2027. Open to any city.", { color: SLATE })],
  }),
  new Paragraph({ spacing: { before: 0, after: 0 }, children: contactLine1 }),
  new Paragraph({
    spacing: { before: 0, after: 120 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 18, color: NAVY, space: 6 } },
    children: contactLine2,
  }),
  new Paragraph({
    spacing: { before: 0, after: 0, line: 264 },
    children: [
      run("Sport Management major (3.87 GPA) and NCAA Division II catcher with three years running registration and merchandise for sell-out national softball camps. Game day operations staff for the Lehigh Valley IronPigs, Minor League Baseball's attendance leader. Four years on the event team for camps headlined by national champions."),
    ],
  }),

  sectionTitle("Experience"),

  jobHead("Lead Camp Staff", "2023 to present", 60),
  org("Jen Schro Catching Camps"),
  bullet(["Hand-picked three straight years by ", { b: "Jen Schroeder" }, ", former UCLA catcher and founder of Jen Schro Catching"]),
  bullet(["Run registration, check-in, and scheduling for three sell-out national camps a year, 100+ campers and families each"]),
  bullet(["First point of contact on site for athletes, coaches, and parents, from arrival through the last autograph"]),

  jobHead("Event Staff", "2022 to present"),
  org("Legacy Creators, professional athlete camps and events"),
  bullet(["Four years on the event team for six to seven camps a year headlined by ", { b: "Jocelyn Alo, Jayda Coleman, Kinzie Hansen, Jordy Bahl, and Megan Faraimo" }]),
  bullet(["Manage athlete logistics, autograph and photo lines, station rotations, and parent communication"]),

  jobHead("Merchandise Manager", "2024 to present"),
  org("7 Deadly Spins Softball Camps"),
  bullet(["Own pricing, inventory, setup, and point of sale for branded apparel at multi-day camps"]),
  bullet([{ b: "$40,000+ in annual merchandise sales" }]),

  jobHead("Game Day Operations Staff", "Summer 2026"),
  org("Lehigh Valley IronPigs, Triple-A affiliate of the Philadelphia Phillies"),
  bullet(["Game day operations at home games and special events for Minor League Baseball's attendance leader"]),

  jobHead("Student-Athlete Advisory Committee (SAAC) Representative", "2025 to present"),
  org("Bloomsburg Athletics"),
  bullet(["One of softball's two representatives to the committee that advises athletics administration on student-athlete policy"]),
  bullet(["Advise the softball program's fundraising through team events and sponsor asks"]),

  jobHead("Additional Experience", "2024 to present"),
  bullet(["On-camera host and producer of camper interview content for 7 Deadly Spins social media"]),
  bullet(["Softball instructor, 7 Deadly Spins. Front desk, The Hitter's Edge training facility."]),
  bullet(["Server, promoted from hostess, Slopeside Pub and Grill"]),

  sectionTitle("Education"),

  jobHead("B.S., Sport Management", "Expected May 2028", 60),
  org("Commonwealth University of Pennsylvania, Bloomsburg"),
  bullet(["3.87 GPA. Dean's List every semester. PSAC Scholar-Athlete, 2025-26."]),
  bullet(["NCAA Division II softball, catcher, Bloomsburg Huskies (PSAC). Sport Management Club member."]),
  bullet(["ZIPD Business Conference (Zeigler College of Business), November 2026; featured by the university"]),
  bullet(["Athletic honors: First Team All-Area and All-Division, Pleasant Valley HS (2025); USA Softball All-American (12U)"]),

  sectionTitle("Skills"),
  new Paragraph({
    spacing: { before: 60, after: 0, line: 264 },
    children: [run("Game day and event operations, camp operations, merchandise and point of sale, sponsor outreach, on-camera hosting")],
  }),
  new Paragraph({
    spacing: { before: 30, after: 0, line: 264 },
    children: [run("Tools: Microsoft Office (Excel, Word, PowerPoint), Google Workspace, Square, Canva, CapCut, Adobe, ChatGPT, Claude")],
  }),
];

const doc = new Document({
  creator: "Jovie Valenzuela",
  lastModifiedBy: "Jovie Valenzuela",
  title: "Jovie Valenzuela Resume",
  subject: "Resume, summer 2027 front office internship",
  styles: { default: { document: { run: { font: FONT, size: 21, color: INK } } } },
  numbering: {
    config: [{
      reference: "bullets",
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 300, hanging: 200 } } },
      }],
    }],
  },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 720, bottom: 648, left: MARGIN, right: MARGIN } } },
    children,
  }],
});

Packer.toBuffer(doc).then((buffer) => fs.writeFileSync(out, buffer));
