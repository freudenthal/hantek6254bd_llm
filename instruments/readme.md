# Instruments

Long-lived probes and harnesses. One directory per instrument.

An instrument has three properties.

1. A name.
2. A documented purpose in the project `testing.md`.
3. A source file under 40 KB.

If a source file passes 40 KB, split the instrument by concern. Give each file one job.

Output goes to `scratch/`. Never to this directory.

Frozen input data that a document cites may live in `<instrument>/data/`. An instrument
adds a file there only by an explicit step (an option such as `--keep`, or a copy that a
stage plan names).
