#!/usr/bin/env python3
"""Check every figure quoted from this directory against the files in it.

 python3 check_figures.py [document ...]

With no argument it reads the three documents of this branch that quote these
figures: this directory's note, the module card and the pull request draft. The
record of the contribution lives on another branch, so it is passed by path when
it is wanted. Each figure is both recomputed from the JSON and required to
appear verbatim in at least one document, and the last block of the script
attributes a figure to the wrong option on purpose, so a run that reports no
divergence has shown that it can report one.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = HERE
DEFAULT = (os.path.join(HERE, 'EQUIVALENCE-NOTE.md'),
           os.path.join(HERE, '..', '..', 'README.md'))
DOCS = tuple(sys.argv[1:]) or DEFAULT
# NOT EVERY TREE CARRIES EVERY DOCUMENT, so a program that opens one by name
# died on a tree without it, before checking anything. Any further document is
# given as an argument. A document that is missing is named and dropped, and a
# run that finds none of them refuses, because a sweep over no text is not a
# check.
texts = {}
for d in DOCS:
 if os.path.exists(d):
  texts[d] = io.open(d, encoding='utf-8').read()
 else:
  print('note: %s is not in this tree, so a figure stated only there is '
        'unchecked by this run' % os.path.basename(d))
if not texts:
 raise SystemExit('none of %r is in this tree, so nothing was read and a '
                  'clean result would mean nothing' % (DOCS,))
rec = '\n'.join(texts.values())

refit = {o: json.load(open(os.path.join(R, 'refit-%s.json' % o))) for o in ('A0', 'A2', 'A4')}
equiv = {o: json.load(open(os.path.join(R, 'equivalence-%s.json' % o))) for o in ('A2', 'A4')}

bad = []
def claim(text, value, fmt='%.4f'):
 shown = fmt % value
 if text != shown:
  bad.append('%r should be %r' % (text, shown))
 if not any(text in v for v in texts.values()):
  bad.append('%r is in none of the four documents' % text)

# the three correlations per option, cross validated over the training partition
for opt, row in (('A0', ('0.6821', '0.7728', '0.7658')),
                 ('A2', ('0.6845', '0.7809', '0.7735')),
                 ('A4', ('0.6748', '0.7752', '0.7732'))):
 for text, c in zip(row, ('accuracy', 'fluency', 'prosody')):
  claim(text, refit[opt]['by_option'][opt][c]['overall']['spearman'])

# the failure counts of the rule
def cells(d):
 out = []
 for c, cv in d['by_construct'].items():
  for m, mv in cv['overall']['measures'].items():
   out.append(mv)
  for dim, dv in cv['by_group'].items():
   for g, gv in dv.items():
    if g == 'csd_change':
     out.append(gv)
     continue
    for m, mv in gv['measures'].items():
     out.append(mv)
 return out

def families(d):
 over, group = [], []
 for c, cv in d['by_construct'].items():
  over.extend(cv['overall']['measures'].values())
  for dim, dv in cv['by_group'].items():
   for g, gv in dv.items():
    if g == 'csd_change':
     group.append(gv)
    else:
     group.extend(gv['measures'].values())
 return over, group

for opt, allf, groupf, excl in (('A2', 56, 48, 16), ('A4', 47, 40, 9)):
 over, group = families(equiv[opt])
 if len(over) != 15 or len(group) != 66:
  bad.append('%s has %d overall and %d group cells' % (opt, len(over), len(group)))
 f = [c for c in over + group if c['verdict'] != 'equivalent']
 fg = [c for c in group if c['verdict'] != 'equivalent']
 e = [c for c in f if c['excludes_zero']]
 if len(f) != allf:
  bad.append('%s failures are %d not %d' % (opt, len(f), allf))
 if len(fg) != groupf:
  bad.append('%s group failures are %d not %d' % (opt, len(fg), groupf))
 if len(e) != excl:
  bad.append('%s failures excluding zero are %d not %d' % (opt, len(e), excl))

# the accuracy table, signed error
a2 = equiv['A2']['by_construct']['accuracy']
for g, n, b, o, dif, lo, hi in (
  ('under 18', 1020, '-0.2058', '-0.2620', '-0.0562', '-0.0880', '-0.0254'),
  ('18 and over', 980, '+0.2697', '+0.3148', '+0.0451', '+0.0097', '+0.0817')):
 cell = a2['by_group']['age'][g]
 if cell['n'] != n:
  bad.append('%s n is %d not %d' % (g, cell['n'], n))
 claim(b, cell['baseline']['signed_error'], '%+.4f')
 claim(o, cell['option']['signed_error'], '%+.4f')
 se = cell['measures']['signed_error']
 claim(dif, se['difference'], '%+.4f')
 claim(lo, se['low'], '%+.4f')
 claim(hi, se['high'], '%+.4f')
 if not se['excludes_zero']:
  bad.append('%s signed error does not exclude zero' % g)
 if abs(se['difference']) <= se['margin']:
  bad.append('%s signed error is inside the margin' % g)

ov = a2['overall']
claim('+0.0272', ov['baseline']['signed_error'], '%+.4f')
claim('+0.0206', ov['option']['signed_error'], '%+.4f')
claim('-0.0066', ov['measures']['signed_error']['difference'], '%+.4f')
if ov['n'] != 2000:
 bad.append('overall n is %d' % ov['n'])
if ov['measures']['signed_error']['verdict'] != 'equivalent':
 bad.append('the overall signed error of A2 on accuracy is not certified equivalent')

# the age gap, which is a derived figure
def gap(d, construct, side):
 g = d['by_construct'][construct]['by_group']['age']
 return g['18 and over'][side]['signed_error'] - g['under 18'][side]['signed_error']

w = gap(equiv['A2'], 'accuracy', 'option') - gap(equiv['A2'], 'accuracy', 'baseline')
claim('0.1013', w, '%.4f')
w4p = gap(equiv['A4'], 'prosody', 'option') - gap(equiv['A4'], 'prosody', 'baseline')
claim('0.1189', w4p, '%.4f')
w4a = gap(equiv['A4'], 'accuracy', 'option') - gap(equiv['A4'], 'accuracy', 'baseline')
claim('0.0247', -w4a, '%.4f')
if w4a >= 0:
 bad.append('A4 does not narrow the accuracy gap')
claim('-0.0062', equiv['A4']['by_construct']['prosody']['overall']['measures']['signed_error']['difference'], '%+.4f')
if equiv['A4']['by_construct']['prosody']['overall']['measures']['signed_error']['verdict'] != 'equivalent':
 bad.append('the overall prosody signed error of A4 is not certified equivalent')

# the conditions
for d in list(equiv.values()) + list(refit.values()):
 for k, v in (('seed', 42), ('resamples', 2000), ('training_utterances', 2000)):
  if k in d and d[k] != v:
   bad.append('%s is %r' % (k, d[k]))
 if 'level' in d and d['level'] != 0.9:
  bad.append('level is %r' % d['level'])

# the check that can fail: a figure the sources do not support must be caught
probe = list(bad)
claim('0.6821', refit['A2']['by_option']['A2']['accuracy']['overall']['spearman'])
if len(bad) == len(probe):
 bad.append('the checker did not catch a figure attributed to the wrong option')
else:
 bad = probe

print('documents: %d' % len(texts))
print('divergences: %d' % len(bad))
for b in bad:
 print(' -', b)
sys.exit(1 if bad else 0)
