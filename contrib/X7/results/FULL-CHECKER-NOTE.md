# The full figure checker of this module

`check_figures.py` beside this note reads every figure of every note of this
module, not only the figures of the card, and it is not part of the request:
the request carries `check_card.py`, which derives the figures of the card
from the records and requires each one there.

What this one does that the other does not:

- it reads every document of the module together with every record of every
  reading, including the readings of 7 December that have a directory of their
  own.
- it binds most figures of the notes to the sentence that claims them, so a
  figure that is right in one place and wrong in another is a divergence.
- it sweeps every document for a figure of four or more decimals that no
  record carries, and measures what share of meaningless figures that sweep
  would accept at each precision, refusing if the sweep stops being a check.
- it names the figures that come from another module's records, with what each
  one is, and refuses an entry that no document states.
- it probes one substitution a wrong answer would make, that F0 reads what F1
  reads, and requires no document to make it.

**Its self-check plants seventeen defects, one of each rule family, in the
document whose claim the rule guards, and requires every one to be refused.**
It also runs the unplanted documents and requires them to pass, because a
program that refuses everything refuses a plant too. A plant the document does
not hold once is reported rather than counted. It needs numpy.

This note is here so that the count above has a document to be required in.
The card of the request does not describe this program, because this program
is not in the request.
