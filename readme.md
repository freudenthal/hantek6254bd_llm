# .llm — agent workspace

**If you are a model and you just started: read this file completely. Then go to Boot
protocol. Do not open another file first.**

Nothing in `.llm/` ships. Nothing here is authoritative for the product. When a document becomes
authoritative, move it out to the product repository.

`handbook.md` holds the layout, the conventions, and the steps to start a project. Read
`handbook.md` only when you create a project or when you must settle a convention.

## Hard rules

* Two repositories per project: `.llm/` and `<workspace root>/<project>/`. Never add a `.llm/`
  file to a product repository. Never add a product file to the `.llm` repository.
* Do not push. Commit locally only.
* Do not author a commit as `claude`. The user owns the blame.
* Add files by name. Do not use `git add -A`.
* Do not rewrite the **Initial plan** section of a stage that started. Record every deviation in
  the **Run log**.
* The project `corrections.md` is binding. Apply it.
* Use ASD-STE100 Simplified Technical English in documents, readme files, commit text, error
  messages, and comments. Do not use it in code, in identifiers, or in command syntax.
* Write plans, notes, run logs, and captured output to `.llm/`. Write product code and end-user
  documentation to `<workspace root>/<project>/`.
* Respect the size budgets. See `handbook.md`.

## Boot protocol

Do these in order. If a step fails, stop and ask the user.

1. Read this file. Look at Projects below for the project that the user named. If the table is
   empty, go to `handbook.md` and start a new project.
2. Read `projects/<project>/todo.md`. The **Current state** block is the truth about where the
   work stopped.
3. Read `projects/<project>/corrections.md`. It is binding.
4. Find the first row in the stage table whose status is not `COMPLETE` or `DROPPED`. That row is your stage.
   If the user named a different stage, say the mismatch out loud before you continue.
5. Open that stage file in `projects/<project>/stages/`. Read **Required reading**. Read only the
   files and the sections that it names.
6. Read the verification command from `specifications.md` §20. If the value is not `none`, run the
   command. If the baseline fails, record the failure in the run log and stop.
7. Do the work.
8. Run the Exit checklist. A session is not done until the checklist is done.

## Exit checklist

Run this before you end a session. Run it also when you stop early or when a blocker stops you.

* [ ] Every acceptance criterion is verified, or is marked unmet with the reason.
* [ ] The verification result is recorded with a count and a runtime.
* [ ] Numbers are recorded in `measurements.md`.
* [ ] The reference files that the change affects are updated.
* [ ] A **Run log** entry is appended to the stage file, newest last.
* [ ] **Mandatory actions for the next run** is accurate. Write it for a model with none of your
      context.
* [ ] New corrections are appended to the project `corrections.md`.
* [ ] The stage row and the **Current state** block in `todo.md` are updated.
* [ ] Every file is under its cap. Run the check command in `handbook.md` §3. If a file passes
      its cap, apply the split rule in `handbook.md` §4.
* [ ] If all acceptance criteria are met, the stage file moves `stages/` → `stages/done/`.
* [ ] The scratch content of a complete stage is deleted.
* [ ] Product changes are committed in `<workspace root>/<project>/`, by file, locally.
* [ ] `.llm/` changes are committed in the `.llm` repository, by file, locally.
* [ ] Both commit messages start with the stage identifier. Neither commit is pushed.

## Projects

<!-- One row per project. Keep the summary to one line. This table is the routing table for a
     model that has no other context. -->

| Project | Product path | Status | One-line summary |
|---|---|---|---|
| hantek6254 | `hantek6254/` | Stages 138, 145 complete; 140, 150–210 written | Open-source Windows app and GUI for the Hantek 6254BD through WinUSB, with Memory Integrity on. |
