# Withheld from this branch

This branch records measurements taken on a shared machine. Where a
reading was taken while another process held that machine, the
record names that process. The fact of another process is part of
the measurement and is kept. What that process was belongs to
another project and is not published here, so its command line is
replaced by a fixed marker.

Substitutions made when this branch was built:

- `contrib/X2/results/a5-refit/pass-test-window-5.json`: 2 occurrence(s) replaced by "another process, command withheld"
- `contrib/X2/results/call-split.json`: 1 occurrence(s) replaced by "another process, command withheld"
- `contrib/X2/results/test-equivalence-a1-a3-2026-12-05/check_figures.py`: 1 occurrence(s) replaced by "workload"

No measurement changed. The substitution is textual. In a
record it affects only the provenance field that named the other
process; where the file above is a program, it affects a comment
or a message of that program and no figure it computes. This
branch substituted in: programs and records.

Files this branch leaves out, with the reason:

- `results/a5-cost/a5-cost.log`: its prose is in the language this work was discussed in, and every record of the reading is beside it
- `results/attention-table.log`: it is the output of a program whose printed lines were in the language this work was discussed in, and a translated log would be output that was never printed. attention-table.json holds every figure of it
- `results/ladders-2026-12-02/ladders.log`: its prose is in the language this work was discussed in, and every record of the reading is beside it
- `results/submodules-top-partial.log`: it is the output of a program whose printed lines were in the language this work was discussed in, and a translated log would be output that was never printed. The records of the readings are beside it
- `results/submodules/into-encoder-uninformative.log`: its prose is in the language this work was discussed in, and every record of the reading is beside it
- `results/submodules/into-layers.log`: its prose is in the language this work was discussed in, and every record of the reading is beside it
- `results/submodules/top.log`: its prose is in the language this work was discussed in, and every record of the reading is beside it
- `results/trim-verdict.log`: it is the output of a program whose printed lines were in the language this work was discussed in, and a translated log would be output that was never printed. The records of the readings are beside it

Nothing else was dropped. A figure stated only in a file above
is not checked by a run of this branch, and the checker that
reads it says so rather than passing.

Sections this branch leaves out of files that stay, with
what each one said. The file they are in is a document
registered before the reading it governs, which is not
rewritten, so the removal is made when this branch is built.
The committed document of this module keeps them:

- `AMENDMENT-13.md`, ### CORRECTED at 13:50 on 5 December 2026: the 52.4 s has no record and is withdrawn (28 lines): the two dated corrections of 5 December
- `AMENDMENT-8.md`, ### CORRECTED at 12:33 on 5 December 2026: a pointer that resolved to nothing (22 lines): the two dated corrections of 5 December

The files named above are the only ones this branch altered
or dropped. Every other file is the module as it was committed.
