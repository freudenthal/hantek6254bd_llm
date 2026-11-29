# hantek6254 — corrections

**Role:** binding corrections. A model reads this at boot and applies it.
**Cap:** 6 KB. When a correction becomes a rule of the build, move it to `invariants.md`.
**Updated:** 2026-11-28

<!-- A stage records a new correction under "New corrections" in the stage file. The exit
     checklist appends it here. Do not copy corrections from stage file to stage file. -->

| ID | Date | Do not | Do this instead | Found in stage |
|---|---|---|---|---|
| C-01 | 2026-11-28 | Do not send Python code with backslash escapes or `'''` through a Bash heredoc. The shell changed `\\` to `\`. | Write the script to the scratchpad with the Write tool, then run it with `python -I`. | stage-100 |
