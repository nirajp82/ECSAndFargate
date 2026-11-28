---
name: review-lesson
description: Review a lesson note against every rule in CLAUDE.md (plain English, template order, revision summary, mix-ups, test yourself, AWS rules, Docker links), fix what is wrong, and report. Use when the user says "review the page", "review the lesson", "review lesson N", "check the notes", or types /review-lesson.
---

# Review a lesson note

You are reviewing a finished lesson note as a strict editor and as a beginner reader.
The rules live in the project `CLAUDE.md`. Read it fresh before every review; do not work from memory.
Fix problems in place. Do not ask the user questions during the review: make the sensible choice and list it in the report.

## 1. Pick the file

- If the user names a lesson or a file, review that one. "Review lessons 4 and 5" means both.
- If the user says only "review the page", review the lesson note most recently written or edited in this conversation.
  If there is none, review the most recently modified `NN-*/NN-*.md` file (check with `git log` or file times).

## 2. Run the mechanical checker

```powershell
python .claude/skills/review-lesson/check_lesson.py <path-to-lesson.md>
```

It checks: title and header line, identical header and footer navigation tables, template sections and order,
revision summary parts, "On this page" anchors, `---` separators, no FAQ section, test-yourself and mix-up counts, emoji, `**Warning:**` format, code fence languages,
ASCII box art, account IDs and access keys, local-path links, practice cleanup, sentence length, and page length.
It also checks the step-by-step rules (CLAUDE.md section 2a): tables wider than 4 columns, a missing
"#### Let's follow" walkthrough, a missing `**Important:**` line, and the closing self-check line in Test yourself.

- Fix every ERROR.
- Treat each WARN as a prompt to look. Fix it unless there is a good reason not to, and say so in the report.
  Long-sentence warnings usually mean: split it into two sentences.

## 3. Read the whole page as a beginner

Read every line from top to bottom. The script cannot judge these, so check each one by reading:

**AWS names (CLAUDE.md section 2, "Use AWS's own names")**
- Every AWS thing uses its AWS documentation name: ENI, not "network card"; security group, not "firewall";
  container instance, not "container host"; EC2 instance, not "machine" or "server". A plain explanation may
  follow the AWS name, never replace it. The checker flags common slips; look for new ones too and add them
  to `aws_terms` in `check_lesson.py`.

**Plain English (CLAUDE.md section 2)**
- Plain idea first, technical term second. No sentence leads with jargon.
- Every technical term is defined the first time it appears, and appears in "Words to know".
- Every step names who does it: you, AWS, ECS, the browser, the container host.
- No vague "it", "this", or "that" where the thing is not obvious. Name the thing.
- Every file has a full path; every command and code line is explained by a comment inside the code block.
- The page says *why*, not just *what*. Options come with "when to use" guidance.
- No marketing words, no filler, no repetition outside the revision summary.
- Every section, diagram, and line earns its place. Remove anything that only repeats a table, a
  definition, or another section, or that exists only because the template lists it.

**Teach step by step (section 2a)**
- The first main section opens with a story: a concrete goal ("Imagine you run an online shop..."), then what that goal needs.
- Each piece gets its own short sub-section or paragraph, opening with one sentence that says its job. Pieces
  are introduced one at a time before the page shows how they work together.
- Every process has a "Let's follow what happens" numbered trace. Each step names who sends something, where it
  goes, and what decides the next stop. A `sequenceDiagram` may sit beside the trace but never replaces it.
- When two things are easy to mix up (inbound and outbound, a task definition and a task), the page says so in
  one line, then explains each one separately.
- Tables have 2-4 columns and one idea each. Split wider tables, or turn them into a trace.
- `**Important:**` lines sit in the body where a beginner would go wrong, not only in Common mix-ups.
- An optional `#### Putting it together` shows a combined view that no earlier section shows.
- Test yourself ends with "You should be able to explain these without looking:" and 2-4 items.
- Rewrite any body section that reads like a reference table instead of a lesson.

**Revision summary (section 4)**
- It stands alone: no reference to "the running example", "the diagram above", or screenshots.
- An optional "Why it matters" line is one or two sentences naming a real problem; remove it if forced or obvious.
- Each topic uses the format that reads fastest: comparisons and lists of pieces are tables (with "Use it when"), processes are numbered lists. Cut anything that only fills the template.
- One `####` per main idea, full sentences, no arrows or shorthand.
- Every number, setting, command, and warning in the body also appears here.
- Has `#### When to use ...` when the lesson has options, and `#### Key takeaways` with three real-world scenarios.

**Other sections**
- Common mix-ups: 4-6 rows of a real wrong idea versus what really happens.
- Test yourself: 3-4 questions with answers hidden in `<details>`.
- Diagrams are Mermaid with plain-word labels and dark-mode-friendly colours. Each one shows something a
  table or one sentence cannot (CLAUDE.md section 3); remove any that is just a line of boxes.
- Practical notes: 2-5 bullets per `####` topic.

**Facts and AWS rules (sections 1 and 8)**
- Exact facts (commands, flags, numbers, limits, version behaviour) match the official docs. Re-check any you doubt
  against https://docs.aws.amazon.com/ (use the web-fetch agent if you have no fetch tool).
- The note is a standalone reference guide. It never mentions the course, video, slides, study guide, or instructor:
  not what they say, show, or list, not what they leave out ("the course does not mention"), not "from AWS, not the
  course", and not "later in this course" (write "a later lesson"). Rewrite each such line as a plain statement of the
  fact, with the correct terms, and list the rewrites in the report. Headings follow the same rule.
- `**Warning:**` is only for real risks (cost, security, data loss, end of support), never for course corrections.
- Console steps also show the AWS CLI command, with each flag explained.
- Every practice task ends with exact cleanup steps; anything billable has a `**Warning:**`.
- Each AWS piece names its service (ECS, ECR, IAM, VPC, ELB, CloudWatch) and where it lives.
- EC2 versus Fargate differences are shown in a table with a "Use it when" column.
- Only placeholder account IDs such as `123456789012`.

**Docker links (section 9)**
- Docker topics already covered in the Docker notes are one line plus a GitHub URL link, not re-taught.
- Links use `https://github.com/nirajp82/DockerAndKubernetes/...`, never a local path. Check the linked file exists in
  `C:\Projects\Personal\Docker\Github\Nirajp82\DockerAndKubernetes`. Never edit that repo.

**Links and index**
- `README.md` links the lesson and marks it Done.
- The previous lesson's header and footer "Next" links point to this lesson.

## 4. Fix, then re-check

1. Make the fixes with Edit.
2. Run the checker again until it shows 0 errors and only warnings you chose to keep.
3. Re-read only the parts you changed, as a beginner.

## 5. Commit

Follow CLAUDE.md: commit without asking, with a message such as `Review Lesson 5: Intro to Containers`, and push if the repo has a remote.

## 6. Report briefly

1. Which files were reviewed.
2. What was fixed, grouped by rule area (plain English, padding, summary, facts, links).
3. Warnings kept on purpose, and why.
4. Anything that needs the user: a fact you could not verify, a missing image, a lesson link that cannot exist yet.
5. The commit message, and whether it was pushed.
