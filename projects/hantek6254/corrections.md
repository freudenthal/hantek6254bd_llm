# hantek6254 — corrections

**Role:** binding corrections. A model reads this at boot and applies it.
**Cap:** 6 KB. When a correction becomes a rule of the build, move it to `invariants.md`.
**Updated:** 2026-11-29

<!-- A stage records a new correction under "New corrections" in the stage file. The exit
     checklist appends it here. Do not copy corrections from stage file to stage file. -->

| ID | Date | Do not | Do this instead | Found in stage |
|---|---|---|---|---|
| C-01 | 2026-11-28 | Do not send Python code with backslash escapes or `'''` through a Bash heredoc. The shell changed `\\` to `\`. | Write the script to the scratchpad with the Write tool, then run it with `python -I`. | stage-100 |
| C-03 | 2026-11-29 | Do not check the GUI with a window built on a bare `Scope`: it loads no user file (zero trim, gain match, volts correction). | Use `scope_factory()` of `gui/app.py`, as the application does. | stage-135 |
| C-04 | 2026-11-29 | Do not trust `find .llm -name '*.md' -size +40k` for the instrument cap: it misses `.py` (`crosscheck.py` was 53 KB). | Also run `find .llm/instruments -size +40k`. | stage-135 |
| C-02 | 2026-11-28 | Do not change the ADC write sequence and then trust the old registers. The ADC power-down cleared `0x33` and `0x55`; a calibration ran with no fine gain effect and saved codes at the limit. | After a change to the route or the start-up writes, measure that each gain register still acts (for example fine gain ±63 → ±0.77 %) before a calibration. | stage-107 |
