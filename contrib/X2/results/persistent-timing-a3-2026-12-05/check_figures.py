#!/usr/bin/env python3
"""Check A3-PERSISTENT-NOTE.md against the three records it compares.

 python3 check_figures.py

Every expectation is derived from a record and then required to appear in the
prose. None is written out here as well: a literal in a checker is a second copy
of the figure, and on 5 December three notes of this module were corrected while
their checkers kept the old value and reported it as a divergence of the note.

A deliberate wrong expectation is asserted at the end, so a run that reports no
divergence has shown it can report one.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
MODULE = os.path.dirname(RESULTS)


def prose(path):
 return re.sub(r'\s+', ' ', io.open(path, encoding='utf-8').read())


def record(name):
 return json.load(open(os.path.join(RESULTS, name, 'persistent-timing.json')))


note = prose(os.path.join(HERE, 'A3-PERSISTENT-NOTE.md'))
card = prose(os.path.join(MODULE, 'README.md'))
bad = []
a3 = record('persistent-timing-a3-2026-12-05')
quiet = record('persistent-timing-a0-replicate-2026-12-05')
dirty = record('persistent-timing-2026-12-05')


def shown(value, fmt, what, where=None):
 """Derive the figure, then require the prose to carry it."""
 want = fmt % value
 if want not in (note if where is None else where):
  bad.append('%s is %s and the document does not carry it' % (what, want))
 return want


# The three readings are of the same twenty recordings, or no pairing is valid.
if not (a3['recording_ids'] == quiet['recording_ids'] == dirty['recording_ids']):
 bad.append('the note pairs the three readings utterance for utterance and they '
            'are not all the same recordings')
for d, name, want in ((a3, 'the A3 reading', 'A3'),
                      (quiet, 'the quiet release reading', 'A0'),
                      (dirty, 'the first release reading', None)):
 if want is not None and d.get('option') != want:
  bad.append('%s has option %r' % (name, d.get('option')))
 if d['threads'] != 4 or d['utterances'] != 20:
  bad.append('%s is not twenty recordings at four threads' % name)
for d, name in ((a3, 'the A3 reading'), (quiet, 'the quiet release reading')):
 if not d.get('is_measurement') or not d.get('card_was_idle_before_and_after'):
  bad.append('%s does not declare itself a measurement with an idle card' % name)

# The table.
shown(dirty['first_utterance_seconds'], '%.3f', 'the first reading first utterance')
shown(dirty['seconds_per_utterance_after_the_first'], '%.3f', 'the first reading rate')
shown(quiet['first_utterance_seconds'], '%.3f', 'the quiet first utterance')
shown(quiet['seconds_per_utterance_after_the_first'], '%.3f', 'the quiet rate')
shown(a3['first_utterance_seconds'], '%.3f', "A3's first utterance")
shown(a3['seconds_per_utterance_after_the_first'], '%.3f', "A3's rate")

# A3 against the quiet release, which the note states is the conservative pair.
if quiet['seconds_per_utterance_after_the_first'] >= dirty['seconds_per_utterance_after_the_first']:
 bad.append('the note calls the quiet release reading the conservative one for '
            'A3 because it is the faster of the two, and it is not')
gain = (quiet['seconds_per_utterance_after_the_first']
        - a3['seconds_per_utterance_after_the_first'])
shown(gain, '%.3f', 'the per-utterance gain')
shown((1 - a3['seconds_per_utterance_after_the_first']
       / quiet['seconds_per_utterance_after_the_first']) * 100, '%.1f',
      'the per-utterance gain as a percentage')
paired = sum(1 for x, y in zip(a3['all_seconds'][1:], quiet['all_seconds'][1:]) if x < y)
shown(paired, '%d', 'the number of paired utterances A3 wins')
if paired != len(a3['all_seconds']) - 1:
 bad.append('the note says A3 is faster in every paired utterance and it wins '
            '%d of %d' % (paired, len(a3['all_seconds']) - 1))
shown(max(a3['all_seconds'][1:]), '%.3f', "A3's slowest utterance")
later = sorted(quiet['all_seconds'][1:])
median = later[len(later) // 2] if len(later) % 2 else (later[len(later) // 2 - 1]
                                                        + later[len(later) // 2]) / 2
if not max(a3['all_seconds'][1:]) < median:
 bad.append("the note says A3's slowest utterance beats the release's median and "
            'the median is %.3f' % median)

# The first utterance, which is where A3 pays.
cost = a3['first_utterance_seconds'] - quiet['first_utterance_seconds']
shown(cost, '%.2f', "A3's extra cost on the first utterance")
shown((a3['first_utterance_seconds'] / quiet['first_utterance_seconds'] - 1) * 100,
      '%.1f', 'that cost as a percentage')
shown(cost / gain, '%.1f', 'the break-even in utterances')
shown(abs(cost - (2500 - 1) * gain) / 3600, '%.2f',
      'the saving over 2,500 recordings in hours')

# The receipt, which is A3's only available control for the install.
state = a3['option_state']
for key, what in (('linear_layers_named', 'the layers named'),
                  ('linear_layers_quantized', 'the layers quantized'),
                  ('layers_replaced', 'the layers replaced')):
 shown(state[key], '%d', what)
if not (state['linear_layers_named'] == state['linear_layers_quantized']
        == state['layers_replaced'] == a3['option_instances_touched']):
 bad.append('the note reads the receipt as naming, quantizing and replacing the '
            'same number of layers and the record gives %r'
            % {k: state[k] for k in state})
# Grouped, because the note writes it that way and a four digit count without
# separators would read as a different number to a reader scanning the line.
if format(state['already_converted'], ',') not in note:
 bad.append('the count of forwards that found an instance already converted is '
            '%s and the note does not carry it'
            % format(state['already_converted'], ','))
pr = a3['persistent_record']
shown(pr['builds_avoided'], '%d', 'the encoder builds avoided')
shown(pr['builds_done'], '%d', 'the encoder builds done')
shown(pr['phonetic_builds_avoided'], '%d', 'the phonetic builds avoided')
if pr['builds_avoided'] < 1:
 bad.append('the note says the path persisted and no build was avoided')
if a3['verify_once']['enabled']:
 bad.append('the note says verify_once was off, as the release has it, and the '
            'record says it was on')

# The limits the note states, each tied to a number.
drift = (dirty['seconds_per_utterance_after_the_first']
         / quiet['seconds_per_utterance_after_the_first'] - 1) * 100
shown(drift, '%.1f', 'the drift between the two release readings')
ratio = (1 - a3['seconds_per_utterance_after_the_first']
         / quiet['seconds_per_utterance_after_the_first']) * 100 / drift
shown(ratio, '%.1f', 'the gain as a multiple of that drift')
if 'There is one A3 replicate' not in note:
 bad.append('the note gives a gain of this size without saying it rests on a '
            'single A3 run, which is the defect this module corrected today')
# The rejection must stay in the note, or a reader meets a speed result alone.
for text, what in (('35 to 49', 'the margins A3 misses the score half by'),
                   ('4.8642e-01', "A3's worst score change"),
                   ('remains rejected', 'the verdict')):
 if text not in note:
  bad.append('%s is not in the note' % what)
# And the card must say which path its 73.3 per cent belongs to.
if '73.3' in card and 'per-call' not in card.split('## Changelog')[0]:
 bad.append("the card keeps its 73.3 per cent without naming the path it is a "
            'figure of, which is the correction this measurement forced')

probe = list(bad)
shown(gain, '%.3f', 'the gain', where=card.split('## Changelog')[1]
      if '## Changelog' in card else '')
if len(bad) == len(probe):
 bad.append('the checker did not catch a figure required of the wrong document')
else:
 bad = probe

print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
