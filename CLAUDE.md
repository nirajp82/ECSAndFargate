# Study notes rules

This repo holds my study notes for the Udemy course **ECS and Fargate** (https://www.udemy.com/course/ecsandfargate/).
I am studying it for **running containers on AWS in real projects**.
`README.md` at the root is the course index. These rules apply to every lesson note, every time.

---

## 1. Workflow when I paste a lesson

I will paste a lesson's video transcript and/or written text, sometimes with screenshots. Then:

1. **Work out the file.** Use one folder per Udemy section (`02-section-name/`) and one file per
   lesson, named with Udemy's lesson number (`05-lesson-name.md`). Lowercase, hyphens.
2. **Treat the transcript as a checklist, not a draft.** It tells you what the lesson covers.
   Your job is to explain it far more clearly than the course does. Do not just tidy it up.
3. **Check facts that must be exact** (commands, settings, numbers, steps, version-specific
   behaviour) against the official AWS documentation (https://docs.aws.amazon.com/ecs/ for ECS and Fargate). Do not guess.
   If the course is wrong or out of date, write the correct fact from the documentation, using
   the correct terms.
4. **The notes are a standalone reference guide, not a commentary on the course.** Never mention
   the course, the video, the slides, the study guide, or the instructor in a lesson note. That
   means no "the course says", "the video shows", "the slides list", "the course does not
   mention", "from AWS, not the course", or "later in this course", and no warnings about course
   mistakes. State each fact plainly, and add missing details as normal content. For a pointer
   forward, write "a later lesson". Course differences go only in the reply (section 7).
5. **Write the file** using the template in section 5.
6. **Save images** I paste to `images/NN-short-name.png` and embed them. If the lesson mentions
   an image I did not paste, leave `<!-- IMAGE: caption -> images/NN-name.png -->` and ask me for it.
7. **Update links:** the course `README.md` lesson table (link it, mark it Done), and the
   "Next" link in the previous lesson's header and footer.
8. **Commit** when a lesson is finished, with a short message naming the lesson, and push if the repo has a remote. Do not ask first.
9. **Reply briefly** (section 7).

---

## 2. How to write: plain English

Write for a beginner, as if explaining to a friend.

- Short sentences, under about 20 words. One idea per sentence. Everyday words.
- **Plain idea first, technical term second:** "The app keeps a copy nearby so it loads faster
  (this is called *caching*)." Never lead with jargon.
- **Define every technical term** the first time it appears.
- **Explain why, not just what.**
- Numbered lists for steps. Bullets or tables for options.
- No marketing words, no filler, no emoji or icons. Write warnings as **Warning:**.
- **Never make me guess what "it" or "this" means.** Name the thing.

### Always answer: who, which file, where?
- Name every player in every step: you, the server, the browser, a teammate, the database.
- Every file gets a full path and a folder tree, real example content, and who writes and reads it.
- Course labels are never enough on their own. Explain each label in plain words the first
  time, and say what it does *not* mean if a beginner could misread it.
- Explain every tool, command, and code line in the running example, even "obvious" ones.
- Explain code with short comments inside the code block, not with a list after it.

### Always say when to use what
Whenever a lesson has options to choose between, say plainly when to pick each one.
Comparison tables get a "Use it when" entry. If the things compared are the columns, make
"Use it when" the last row. If the things are the rows, make it the last column. Never both,
and never a table with empty cells. The revision summary gets a
`#### When to use ...` topic as a table: choice | use it when | example.

### Show, don't just name
When the course only names a technique, show a short concrete example first, then name it.

### Keep it short, but never useless
- Aim for 250-400 lines of text per lesson. The revision summary is about 40 lines.
- Say each idea once in the body. Only the revision summary and FAQ may repeat it.
- One everyday comparison per main idea, in 1-3 sentences.
- Do not re-teach earlier lessons: one line plus a link. Do not teach later lessons either.
- Cut repetition, never facts. If an important detail pushes past the limit, keep it.

### Beginner read-through before finishing
Read every sentence as someone new to the subject and ask: Who is doing this? Which file or
thing, and where is it? Do I know every word? If any answer is "not sure," rewrite it.

---

## 3. Explaining techniques (pick the ones that help)

| Technique | What it is |
|---|---|
| Overview table | Before the details, a table of the lesson's main parts in plain words. |
| Everyday comparison | Compare each big idea to something from daily life. |
| One running example | One realistic task used through the whole lesson. |
| Concrete details | Real file names, real content, the exact command, the exact output. |
| Step-by-step walkthrough | For a process, one sub-section per step with exactly what happens. |
| Remember this | A one or two-line memory hook in a quote block starting **Remember this:** |
| Common mix-ups table | Wrong idea versus what really happens. 4-6 rows. |
| Test yourself | 3-4 quiz questions with answers hidden in `<details>`. |
| Warnings | Real risks with a concrete example of what goes wrong. |

### Diagrams: always Mermaid
Use as many Mermaid diagrams as help (```mermaid blocks), never ASCII box art.
- `flowchart TD` for a process or decision. `flowchart LR` with `subgraph`s for where things
  live and how they connect. `sequenceDiagram` for who sends what to whom, step by step.
- Plain-word node labels, `<br/>` for line breaks, colours that work in dark mode.
- Put one overview diagram at the top of the revision summary showing where the idea fits.
- Use ```text blocks only for literal content: folder trees, command output.

---

## 4. Revision summary (top of every lesson)

I revise from the top of each lesson, so it must stand on its own.

- **Why it matters (optional):** one or two plain sentences naming the real problem the idea
  solves. Leave it out when the problem is obvious. Never pad it into a forced chain of steps.
- **Pick the format that reads fastest, not the same format every time.** Think about the
  content before writing it:
  - Two or more things compared on the same points: a **table**, one column per thing, one row
    per point, ending with a "Use it when" row or column. Never a run of bullets or paragraphs.
  - A set of named pieces: a table of piece | what it is | (service or example).
  - Who does what: a two-column table.
  - A process: a numbered list or a small diagram.
  - A single idea: two or three short sentences.
- Never one long sentence joining ideas with "and," "while," or "then."
- Shorter is better. Keep only what I need to revise; a page should not grow just to fill the template.
- Group by topic, with one `####` heading per main idea. Full sentences. No arrows or
  shorthand in place of words.
- Cover every fact I need: each main idea, command, setting, number, and warning.
- Never refer to the running example or the screenshots. Describe any example fully.
- End with `#### Key takeaways`: one bullet per real-world FAQ question, starting with the scenario in bold, then the answer.

---

## 5. Lesson template (follow this order)

````
# Lesson N — Lesson name

**Course:** [Course name](course-url) &nbsp;·&nbsp; **Section N:** Section name &nbsp;·&nbsp; **Completed:** Month D, YYYY

| Previous | Course | Next |
|:---|:---:|---:|
| [← Previous lesson](NN-previous.md) | [Course index](../README.md) | [Next lesson →](NN-next.md) |

---

**On this page**
(Table linking every ## and ### heading in order. GitHub anchors: lowercase, punctuation
removed except hyphens, spaces become "-". "My notes / practice" -> #my-notes--practice)

---
### Revision summary
### Words to know        (table: term | one plain sentence; every course term, before use)
### 1. First main idea   (opens with the running example in a few lines; #### sub-sections:
                          comparison, steps, example, diagram, why it matters)
### 2. Second main idea ...
### Common mix-ups
### Test yourself
### Practical notes      (cost, performance, limits, security, real-world pitfalls,
                          trade-offs: whatever applies; 2-5 bullets per #### topic)
## My notes / practice   (- [ ] small, specific hands-on tasks)
## FAQ
(footer: the same navigation table as the header)
````

- Main sections are `###`, separated by `---`. Sub-sections are `####`.
- No "big picture" or "recap" section: the revision summary already does both jobs. Aim for 10 FAQ
  questions, and never repeat in the body what a table or diagram already shows.
- The header and footer navigation tables are identical. Never use a `>` blockquote for the header.
- First lesson: "Start of course" in Previous. Last lesson: "End of course" in Next.

---

## 6. FAQ rules

- Format: `**Q1. Question?**` in bold, with the answer on the next line. Number in order, no gaps.
- 10-13 questions following the lesson's order. Answers are 1-3 plain sentences that stand alone.
- End with 3 "(Real world)" questions framed as real scenarios:
  "A team lead asks... How do you answer?"
- Word each question the way a beginner would ask it out loud:
  - Asking about a term? Put it in quotes: *What does "idempotent" mean?*
  - Name the thing. Never a vague "it."
  - One thing per question, everyday words, no idioms, no jargon except the term asked about.
- Read every question on its own, out of context. If it could be misread, rewrite it.

When I ask a follow-up question, answer it in chat first. If I want it added, add it to the
right section plus matching FAQ, mix-up, and test-yourself entries.

---

## 7. What to tell me when done

1. What was created or changed, with file links.
2. Where the video and the written text differed, and which one you followed.
3. What you added beyond the course (comparisons, examples, extra facts), so I can check it.
4. Anything the course got wrong or out of date, and the correct fact the notes use instead (in this reply only, never in the notes).
5. Missing images to paste.
6. That it is committed and pushed, with the commit message.

---

## 8. AWS-specific rules

- **Cost first.** AWS bills for running resources (Fargate tasks, load balancers, NAT gateways).
  Every hands-on task in "My notes / practice" ends with the exact cleanup steps, and any step
  that starts something billable says so with a **Warning:** line.
- **Console and CLI.** When the course clicks through the AWS console, also give the matching
  AWS CLI command where one exists, with each flag explained in a comment. Check every command
  against the AWS CLI reference.
- **Name every AWS piece.** Say which service each thing belongs to (ECS, ECR, IAM, VPC, ELB,
  CloudWatch) and where it lives (account, region, VPC, subnet). A diagram with one `subgraph`
  per place helps here.
- **ECS on EC2 versus Fargate.** Whenever a lesson's idea differs between the two launch types,
  say so in a small table with a "Use it when" column.
- **Never put real account IDs, access keys, or ARNs** from my account in the notes. Use
  placeholders such as `123456789012`.

---

## 9. My Docker notes: link them, do not re-teach

I finished a Docker course before this one. ECS and Fargate run Docker containers, so many
lessons build on it. Before writing a lesson, search my Docker notes for the same topic.

- **Notes repo:** `C:\Projects\Personal\Docker\Github\Nirajp82\DockerAndKubernetes`, also on
  GitHub at https://github.com/nirajp82/DockerAndKubernetes. Topics: Docker overview and the OS
  kernel, container lifecycle, commands, `docker run` (tags, port mapping, interactive mode),
  images (Dockerfile, building, environment variables, ENTRYPOINT versus CMD), Docker Compose.
- **Sample apps:** `C:\Projects\Personal\Docker\BuildDockerImage` has a .NET web API
  (`MyWebApi/`) and a Python app (`Python_App/`), each with a Dockerfile. Prefer one of these as
  the running example when a lesson builds, pushes, or runs an image, so I deploy something I
  already know.
- **If my Docker notes cover a topic,** write one line and a link instead of explaining it again,
  then spend the space on what ECS or Fargate adds. Link with the GitHub URL, for example
  `[Port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md)`,
  never with a local folder path, because local paths break on GitHub.
- **Show the mapping** when a Docker idea has an ECS equivalent, for example `docker run -p`
  versus a task definition's port mappings, or a Compose file versus a task definition with
  several containers. A two-column table with a "Use it when" column works well.
- **Read-only.** Never edit, commit to, or push the Docker repo from this project.

---

## 10. Reviewing a page

When I say "review the page", "review the lesson", or "review lesson N", use the `review-lesson` skill
(`.claude/skills/review-lesson/`). It reads this file fresh, runs `check_lesson.py` for the mechanical rules,
re-reads the whole page as a beginner against every section above, fixes what is wrong, commits, and reports.
Also run the review on every new lesson before step 8 (commit) of the workflow.
