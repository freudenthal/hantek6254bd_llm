# Handbook

Read this file only when you create a project or when you must settle a convention. The boot
path is `readme.md`.

## 1. Layout

```
<workspace root>/
├── <project>/         Product code. Own repository. Documents never go here.
└── .llm/              Workspace documents. Own repository.
    ├── readme.md          The entry point. Boot protocol and exit checklist.
    ├── handbook.md        This file. Layout, conventions, and project creation.
    ├── templates/         Blank files. Copy them into a new project.
    ├── projects/<project>/ One directory per project. Same name as the product directory.
    ├── planning/          Early planning that crosses more than one project.
    ├── references/        External material. Read only.
    ├── instruments/       Long-lived probes and harnesses.
    └── scratch/           Output that you delete.
```

## 2. Project files and their roles

| File | Question that it answers | Rewritten when |
|---|---|---|
| `readme.md` | What is this and why does it exist? | The goal changes |
| `specifications.md` | Where is the reference material, and what is fixed? | The build changes |
| `todo.md` | Where did work stop and what is next? | Every session |
| `glossary.md` | What does this word mean? | A term is added |
| `decisions.md` | What did we choose and why? | A decision is made |
| `invariants.md` | What must stay true? | An invariant is added |
| `systems.md` | What are the parts and what does each do? | A system is added |
| `testing.md` | How do we verify? | A check is added |
| `measurements.md` | What numbers did we record? | Every measured run |
| `known-gaps.md` | What is still wrong? | A defect opens or closes |
| `corrections.md` | What went wrong before and must not repeat? | A correction is found |
| `backlog.md` | What stages are not written yet? | The plan changes |
| `stages/stage-NNN-*.md` | What is this one unit of work? | The run log, corrections, and next-run sections change. The initial plan does not |

Keep the roles apart. One question, one file. This table is the only list of the project files.
Do not copy it into another file.

## 3. Size budgets

| Item | Cap |
|---|---|
| Boot read total | 40 KB |
| `readme.md` at the root | 4 KB |
| `handbook.md` | 12 KB |
| `todo.md` | 6 KB |
| Any index file | 6 KB |
| Any content file | 40 KB |
| `corrections.md` | 6 KB |
| Stage plan text, without the run log | 16 KB |
| Run log entries in one stage file | 3 |
| One source file in `instruments/` | 40 KB |

The boot read is `readme.md`, `todo.md`, `corrections.md`, the stage file, and the files that
**Required reading** names. Their sizes must sum to 40 KB or less. Check the caps with both
commands. The first misses source files; the second finds them (a 53 KB `crosscheck.py` in
stage 135):

```
find .llm -name '*.md' -size +40k
find .llm/instruments -size +40k
```

The second command also prints data files in `instruments/<name>/data/`. They are inputs, not
source files, and have no cap. Name them in the run log.

If a stage needs a fourth run, the stage was too big. Say so in **Open questions**. Split the
remainder into a new stage.

## 4. The split rule

1. Cap any document at 40 KB.
2. If the document passes the cap, make a directory with the same name.
3. Move all content into shards in that directory.
4. Reduce the parent file to an index. Write one line per shard. Cap the index at 6 KB.
5. Shard reference content by topic. Shard log content by stage range.
6. Never keep the same content in the parent and in a shard.
7. Apply the cap to a shard. If a shard passes 40 KB, split the shard again.

Use `templates/index.md` for the parent file.

## 5. Start a new project

1. Confirm that `<workspace root>/<project>/` exists and holds a `.git/` directory. If the
   directory is missing, ask the user. If `.git/` is missing, ask the user before `git init`.
2. Run `mkdir -p projects/<project>/stages/done projects/<project>/systems`. Use the same name
   as the product directory.
3. Copy every template except `readme.md`, `plan.md`, and `index.md` into `projects/<project>/`.
4. Rename `project-readme.md` to `readme.md`.
5. Fill `readme.md` and `specifications.md` first, from what the user told you. Ask about a gap.
   Do not guess.
6. Set the verification command in `specifications.md` §20. If the project has no command, write
   `none`.
7. Break the work into stages. A stage is one sitting. A stage has its own acceptance criteria.
   A stage leaves verification green. A stage is worth one commit in each repository that it
   changes.
8. Apply the stage budget: no more than 8 acceptance criteria, and no more than 6 files touched.
   If a stage passes the budget, split the stage.
9. Copy `templates/plan.md` into `stages/` for each stage. Name it `stage-NNN-<slug>.md`.
10. Write the stages that you did not detail into `backlog.md`.
11. Fill the stage table in `todo.md`.
12. Add one row for the project to the Projects table in `readme.md` at the root.
13. Commit `.llm` locally: `<project>: new project`. Do not push.

## 6. Conventions

**Status vocabulary.** Use these exact words in a stage header and in the todo table.

| Status | Meaning |
|---|---|
| `NOT STARTED` | No work done. No run log entries. |
| `IN PROGRESS` | Work started. Acceptance criteria not all met. |
| `BLOCKED` | Work cannot continue. The blocker is named in **Open questions**. |
| `COMPLETE` | All acceptance criteria verified. Verification passed. File in `stages/done/`. |
| `DROPPED` | Work abandoned. The reason is in **Open questions**. File in `stages/done/`. |

The stage table in `todo.md` is the truth. The directory of the file is hygiene. If the two
disagree, trust the table and move the file.

**Numbering.** Number stage files in tens. Insert between the neighbors. Never reuse a number,
even for a recovery stage. Number document sections in tens. A subsection takes the units digit of
its parent: `## 10.` has `### 11.` to `### 19.`. Append. Never renumber. Never reuse.

**Cross-references.** Cite a section by number and title, for example
`specifications.md §30 Directory layout`.

**Dates.** Write `YYYY-MM-DD`. Never write "yesterday" or "last run".

**Uncertainty.** Mark anything that you did not verify with `ASSUMPTION:` in the text. A later
context cannot tell a guess from a finding without the label.

**Verification results.** Always give a count and a runtime: `142 passed, 0 failed, 11.4s`.

**Corrections.** The project `corrections.md` is the only correction store. A stage records a new
correction under **New corrections**. The exit checklist appends it to `corrections.md`. Do not
copy corrections from stage file to stage file.

**Run logs.** The run log lives in the stage file. No other file records a run. To find a past
run, list `stages/done/`.

**Git.** Two repositories per project: `.llm/` and `<workspace root>/<project>/`. Never mix their
files. Do not push. Do not author as `claude`. Add by file. Start every commit message with the
stage identifier: `stage-020: <summary>`. A stage that changes both repositories makes two
commits. Commit the product repository first.

## 7. Instruments and scratch

An instrument is a long-lived probe or harness. It lives in `instruments/<name>/`. Document its
purpose in the project `testing.md`. Cap one source file at 40 KB. If a source file passes the
cap, split it by concern.

Scratch is output that you delete. It lives in `scratch/<name>/`. Delete the content when the
stage that made it moves to `stages/done/`. Never cite scratch from a document.

If you cite a file, the file is not scratch. Move it to `instruments/` or to `references/`.

## 8. Planning

`planning/` holds early planning that crosses more than one project.

* `directions/` — a design direction under discussion.
* `surveys/` — a comparison of options or libraries.
* `questions/` — open questions with no answer yet.

Promotion rule:

1. When a direction produces a decision, write the decision in the project `decisions.md`.
2. Add a line at the top of the planning file: `SUPERSEDED by <project>/decisions.md §NNN`.
3. Do not keep the reasoning in two places.

Apply the 40 KB cap and the split rule to a planning file.
