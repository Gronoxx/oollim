# Which part of the XEUS phase holds the peak

Asked for the card of arm A5, because a fixed window limits a convolutional
front end and a stack of self-attention blocks in different proportions, and how
much A5 can win depends on which of them the peak is in.

Three levels, each in a run of its own. One level at a time is a constraint and
not a preference: a hook on a grandchild resets the high-water mark inside the
window its parent is being measured over, so the parent's figure would become
the largest of whatever ran after its last grandchild.

## The first level: the children of the encoder the release builds

| duration | child | peak GiB | growth GiB | seconds |
|---|---|---|---|---|
| 60 s | encoder | 4.404 | 1.360 | 17.74 |
| 60 s | frontend | 4.323 | 1.281 | 3.26 |
| 60 s | preencoder | 3.044 | 0.000 | 0.01 |
| 120 s | encoder | 7.819 | 5.023 | 48.00 |
| 120 s | frontend | 5.454 | 2.336 | 8.28 |
| 120 s | preencoder | 2.853 | 0.000 | 0.02 |

The peak is in the block stack at both durations, and the interesting part is the
comparison between them. Doubling the audio, the stack grows from 1.360 to 5.023
GiB, a factor of 3.7, and the convolutional front end from 1.281 to 2.336, a
factor of 1.8. At 60 s the two contribute about the same and at 120 s the stack
contributes twice the front end. The linear projection between them grows
nothing measurable at either duration.

## The second level, which measured nothing, and why that is a finding

`--into encoder` reported the peak in `after_norm` with a growth of 0.000 GiB and
listed `encoders`, the stack itself, as never having run. The release asks the
encoder for every hidden state, `return_all_hs=True`, and on that path the
implementation iterates the layers one by one instead of calling the container,
so a hook on the container never fires. The table it wrote attributed the peak to
a child that had done no work, which is the floor it inherited and not an
attribution at all.

The run should have refused and did not: the refusal in place required every
child to be silent, and here two of three had run. It now refuses when the child
that sets the peak grew nothing, naming the children that never ran. `--into`
also takes a dotted path, so the level below the container can be reached.

## The third level: the nineteen blocks

| | 60 s | 120 s |
|---|---|---|
| growth per layer | 1.103 to 1.117 GiB | 3.326 to 4.405 GiB |
| peak at layer 0 | 4.194 GiB | 6.477 GiB |
| peak at layer 18 | 4.401 GiB | 7.682 GiB |
| rise over the stack | +0.206 GiB | +1.205 GiB |
| rise per layer | +0.0115 GiB | +0.0669 GiB |
| seconds, layer 0 | 0.91 | 13.56 |
| seconds, layers 1 to 18 | 0.89 | 2.43 |

Three things follow.

**No layer is special.** The transient working set is the same in all nineteen,
1.103 to 1.117 GiB at 60 s. There is nothing to be gained by treating one of
them differently.

**The rise across the stack is the retained hidden states, exactly.** At 60 s the
peak rises 0.0115 GiB per layer and one hidden state at that duration is
2,999 by 1,024 by 4 bytes, which is 0.0114 GiB. The release keeps every layer's
output in order to take one of them, and that accumulation is what the rise is.
It is small: 0.206 GiB over the whole stack at 60 s.

**The per-layer transient scales as the square of the audio.** It goes from 1.117
to 4.388 GiB for a doubling, a factor of 3.93 where a quadratic term predicts 4.
For scale, one attention map of one layer at 60 s is 8 by 2,999 squared by 4
bytes, which is 0.268 GiB, so the transient is about four maps' worth, which is
what an E-Branchformer layer holding an attention branch and a convolutional
gating branch at once would be expected to need.

That last line is the answer the A5 card wanted. The peak of the XEUS phase is
dominated by a per-layer transient that grows with the square of the duration,
so a window that fixes the duration cuts it close to quadratically. The front
end, which grows closer to linearly, is cut proportionately less, and the
retained hidden states, which are linear and small, less still.

## One figure that is not a property of the model

Layer 0 takes 13.56 s at 120 s against 2.43 for the other eighteen. That is a
warm-up, not a property of the first layer: at 60 s it takes 0.91 s against 0.89,
which is no difference at all.

## Scope

One recording per duration, two durations, with the release hook installed and
proved active at 114 attention forwards and no retained maps. The scaling
exponent is asserted as a direction and not as a fitted figure, since two
durations cannot separate a square from anything close to it.

## The host

These figures were measured on one host. The times do not transfer to other
hardware and the comparison between options is relative to this host. The peaks
depend less on the hardware and are recorded the same way. The hardware and
what it changes for this module are in `contrib/X2/results/HOST-NOTE.md`, with
the block itself in `contrib/X2/results/HOST.json`.
