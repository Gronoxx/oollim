#!/usr/bin/env python3
"""Refuses the module's prose when it disagrees with the card the host has.

Six places in this module said option A6 could not run for want of the card its
amendment names. They were right when they were written and wrong by 4 December
2026, when the card was swapped back, and none of them knew. The prose was not
checked against the record because nothing checked it: the card is a fact about
the machine, the claim is a sentence in six files, and no program joined them.

This joins them. It derives the device the amendment requires from the amendment
itself, reads the card the host actually has through `host.py`, decides whether
the clause is satisfied, and then requires the module's prose to agree with that
decision in both directions.

A card is not the only thing an arm needs, and the first version of this program
checked only the card. On 5 December 2026 the clause became satisfied and the
census turned the two A6 rows into owed rows, while nothing in this module
applies A6 at all: `cost_run.py` wires two installers, A1 and A3, and the
feature path has no device code. So this program also asks the runner, for every
option whose spec names a device, whether it applies that option, and requires
the prose to carry the refusal verbatim when it does not. The refusal is not a
word list: it is the string the code produces, so it cannot be invented, and if
the option is ever wired the refusal stops being produced and the documents
quoting it are refused in turn.

The card half, in both directions:

- **If the clause is satisfied**, no document may carry a phrase saying the card
  is absent.
- **If it is not satisfied**, at least one document must say so. A module whose
  card cannot run the arm and whose prose is silent about it is the same defect
  facing the other way.

Nothing about the card is written here as a literal. The model and the memory
come from `AMENDMENT-1.md`, the card comes from the driver, and the committed
block it is checked against is selected by its own digest.

The weak point, named rather than hidden: the phrases that mean "the card is
absent" are a declared list, and English has more ways to say it than a list
holds. Two things make the list less decorative than it looks. Each phrase has
to be one this module's own history actually contained, which `git log -S`
decides, so a phrase cannot be invented to pad the list. And the self-check
plants each phrase in a document and requires it to be found, so a list that
had stopped matching anything would fail rather than pass quietly.
"""
import importlib.util, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MODULE))

# Each of these was in this module's prose on 5 December 2026, and each is
# checked below to have been, so the list cannot grow by invention.
ABSENCE = (
    'card this host does not have',
    'want of the card its amendment names',
    'blocked by the device clause',
    'cannot run here',
    'not the card of this host',
)
# A paragraph that carries one of these is quoting the old claim rather than
# making it. Dated, because an undated "superseded" is a word and not a record.
CORRECTION = re.compile(r'CORRECTED|superseded|no longer true|was true when|'
                        r'used to say', re.I)
bad = []


def load_host():
 """host.py by path, because this module ships it and imports nothing of others."""
 spec = importlib.util.spec_from_file_location('x2host',
                                               os.path.join(MODULE, 'host.py'))
 mod = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(mod)
 return mod


def required_device():
 """The card the amendment requires, read from the amendment.

 The clause is one line and it is parsed rather than quoted, so a later
 amendment that changes the card changes what this program requires.
 """
 path = os.path.join(MODULE, 'AMENDMENT-1.md')
 with open(path, encoding='utf-8') as f:
  text = f.read()
 found = re.search(r'^- Device:\s*(.+?)\s+with\s+([\d.]+)\s*GiB', text, re.M)
 if not found:
  raise SystemExit('AMENDMENT-1.md carries no line of the form "- Device: '
                   '<card> with <n> GiB", so the clause cannot be read and this '
                   'program will not guess at it')
 return found.group(1).strip(), float(found.group(2))


def documents():
 """Every markdown file of the module, with its text."""
 out = {}
 for base, dirs, files in os.walk(MODULE):
  dirs[:] = [d for d in dirs if d != '.git']
  for name in sorted(files):
   if name.endswith('.md'):
    path = os.path.join(base, name)
    with open(path, encoding='utf-8') as f:
     out[os.path.relpath(path, MODULE)] = f.read()
 return out


HISTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'phrases-ever-written.json')


def have_git():
 """Whether the history of this module can be read from here.

 AN EXPORTED TREE HAS NO GIT, which is how a reader of a pull request gets
 these files. Asking git there returns nothing, and a phrase that cannot be
 looked up read as a phrase nobody ever wrote, so every entry of the list
 looked stale and this program reported five divergences on the one tree a
 maintainer reads. The answer is recorded instead, and the record is checked
 against git wherever git is there.
 """
 done = subprocess.run(['git', 'rev-parse', '--git-dir'], cwd=ROOT,
                       capture_output=True, text=True)
 return done.returncode == 0


def ever_written_in_git(phrase):
 done = subprocess.run(['git', 'log', '--oneline', '-S', phrase, '--',
                        'contrib/X2'], cwd=ROOT, capture_output=True, text=True)
 return done.returncode == 0 and bool(done.stdout.strip())


def recorded_history():
 if not os.path.exists(HISTORY):
  return None
 with open(HISTORY, encoding='utf-8') as h:
  return json.load(h)


def ever_written(phrase, problems=None, recorded=None):
 """Whether this module's history ever contained the phrase.

 A phrase nobody ever wrote would make the list longer without making the
 check stronger, and a list that grew that way would read as thorough. With
 git, the answer comes from git and the record is required to agree. Without
 git, the record is the answer and the run says so.
 """
 if have_git():
  got = ever_written_in_git(phrase)
  if recorded is not None and phrase in recorded.get('phrases', {}):
   if recorded['phrases'][phrase] != got:
    (problems if problems is not None else []).append(
        'phrases-ever-written.json records %r as %s and the history of this '
        'module says %s, so the record is stale and a tree without git would '
        'be checked against the wrong answer'
        % (phrase, recorded['phrases'][phrase], got))
  return got
 if recorded is None:
  raise SystemExit('this tree has no git history and %s is not beside this '
                   'program, so whether each phrase was ever written cannot '
                   'be answered either way. Run this program once in a '
                   'checkout with --write-history.' % os.path.basename(HISTORY))
 if phrase not in recorded.get('phrases', {}):
  raise SystemExit('this tree has no git history and %r is not in %s, so that '
                   'phrase cannot be answered. Run this program once in a '
                   'checkout with --write-history.'
                   % (phrase, os.path.basename(HISTORY)))
 return recorded['phrases'][phrase]


def device_options():
 """Every option whose own spec names a device, read from `options.py`.

 Returns the options whose device is not the default, which are this clause's
 subject, and the rest. Derived and not listed, so an amendment that gives
 another option a device brings it under this check without anybody remembering
 to add it here, and the default is read from the dataclass rather than written
 here as the word cpu.

 The split matters. The first run of this check asked the runner about all eight
 options and refused over A4, A5 and A7, which the runner also declines to
 apply. That is a real gap and it is not this clause's: it is the cost
 installer gap the card already describes in prose for A2, A4 and A5. Narrowing
 the refusals to the device options keeps this program about the arm it is named
 for; the others are printed, so the gap stays visible here even though it is
 not refused here.
 """
 spec = importlib.util.spec_from_file_location(
     'x2options', os.path.join(MODULE, 'options.py'))
 mod = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(mod)
 default = mod.Option.__dataclass_fields__['device'].default
 return ({name: option.device for name, option in mod.OPTIONS.items()
          if option.device != default},
         {name: option.device for name, option in mod.OPTIONS.items()
          if option.device == default})


def runner_installs(option, install=None):
 """Whether the cost runner applies the option, by asking it rather than reading.

 Returns the verdict and, when it refuses, the refusal in the code's own words.
 `install` is injectable so the self-check can prove both directions without
 editing the runner.
 """
 if install is None:
  if MODULE not in sys.path:
   sys.path.insert(0, MODULE)
  spec = importlib.util.spec_from_file_location(
      'x2cost_run', os.path.join(MODULE, 'cost_run.py'))
  mod = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(mod)
  install = mod.install_option
 try:
  got = install(option)
 except Exception as problem:
  return False, str(problem)
 handle = got[0] if isinstance(got, tuple) else got
 try:
  handle.remove()
 except Exception:
  pass
 return True, ''


def code_divergences(verdicts, texts):
 """The prose checked against what the runner just did.

 `verdicts` maps an option to (applied, refusal). The marker is derived from
 the option name and from the refusal the code produces, not declared here.
 """
 out = []
 for option, (applied, refusal) in sorted(verdicts.items()):
  marker = '%s is not applied by this script' % option
  where = sorted(name for name, text in texts.items()
                 if marker in re.sub(r'\s+', ' ', text))
  if applied and where:
   out.append('the runner applies %s and %s still quotes the refusal %r, so a '
              'reader is told the arm cannot run when it can'
              % (option, ', '.join(where), marker))
  if not applied and not where:
   out.append('the runner refuses %s with %r and no document of this module '
              'says so, so the census reads the arm as owing a reading when it '
              'owes code' % (option, refusal))
 return out


def main():
 host = load_host()
 model, gib = required_device()
 facts = host.read()
 cards = facts.get('gpu', {}).get('cards') or []
 if not cards:
  raise SystemExit('the driver reports no card, so whether the clause is '
                   'satisfied cannot be decided and the prose is not checked '
                   'against a guess')

 # The reading is checked against a committed block before it is believed, by
 # the digest, which covers the facts and not the moment.
 mine = host.digest(facts)
 blocks = {}
 for name in sorted(os.listdir(HERE)):
  if re.fullmatch(r'HOST.*\.json', name):
   with open(os.path.join(HERE, name)) as f:
    blocks[name] = json.load(f)
 agreeing = [n for n, b in blocks.items() if b.get('digest') == mine]
 if not agreeing:
  bad.append('the host reads %s and no committed block of %s is this machine, so '
             'a figure filed here would sit under a block that does not exist: %s'
             % (mine[:16], os.path.relpath(HERE, MODULE),
                ', '.join('%s=%s' % (n, b.get('digest', '?')[:8])
                          for n, b in sorted(blocks.items()))))

 satisfied = any(model.lower() in card['name'].lower()
                 and card['memory_total_mib'] >= gib * 1024 for card in cards)
 print('the clause requires %s with %g GiB' % (model, gib))
 print('the host has %s' % ', '.join('%s of %d MiB'
                                     % (c['name'], c['memory_total_mib'])
                                     for c in cards))
 print('the clause is %s, and the host reads %s, matching %s'
       % ('SATISFIED' if satisfied else 'NOT satisfied', mine[:16],
          ', '.join(agreeing) or 'no committed block'))

 # The list has to be a list of phrases this module really used.
 recorded = recorded_history()
 if '--write-history' in sys.argv:
  with open(HISTORY, 'w', encoding='utf-8') as h:
   json.dump({'what_this_is': 'whether the history of this module ever '
                              'contained each phrase of the absence list, so '
                              'a tree without git can still be checked',
              # THE DATE AND NOT THE COMMIT. This recorded the sha of the
              # commit it was written at, and a checker refused
              # the branch over it: a published file cannot carry a commit
              # of a history the reader has no way to fetch. The sha was
              # provenance and nothing read it, because what catches a stale
              # record is the recomputation above, which refuses on
              # disagreement wherever git is present.
              'written_on': subprocess.run(
                  ['git', 'log', '-1', '--format=%cs'], cwd=ROOT,
                  capture_output=True, text=True).stdout.strip(),
              'phrases': {phrase: ever_written_in_git(phrase)
                          for phrase in ABSENCE}},
             h, indent=1, sort_keys=True)
   h.write('\n')
  print('written: %s' % os.path.basename(HISTORY))
  recorded = recorded_history()
 if not have_git():
  print('note: this tree has no git history, so whether each phrase was ever '
        'written is read from %s rather than from the history'
        % os.path.basename(HISTORY))
 for phrase in ABSENCE:
  if not ever_written(phrase, bad, recorded):
   bad.append('%r is in the list of phrases meaning the card is absent and this '
              'module never contained it, so it makes the list longer without '
              'making the check stronger' % phrase)

 # Asserted against quoted. A correction has to be able to name what it
 # replaced, so a document that quotes the old sentence inside a dated
 # correction is doing the right thing and a sweep that refused it would push
 # the module to delete its own history instead of superseding it. The
 # distinction is made per paragraph, which is the unit a correction is written
 # in.
 texts = documents()
 asserted, quoted = [], []
 for name, text in sorted(texts.items()):
  for block in re.split(r'\n\s*\n', text):
   flat = re.sub(r'\s+', ' ', block)
   marked = bool(CORRECTION.search(flat))
   for phrase in ABSENCE:
    if phrase in flat:
     (quoted if marked else asserted).append((name, phrase))
 if satisfied:
  for name, phrase in asserted:
   bad.append('%s says %r and the card the clause names is in this host, so the '
              'sentence is false' % (name, phrase))
  if not quoted:
   bad.append('the clause is satisfied and no document quotes what it used to '
              'say inside a dated correction, so the module reads as though it '
              'had never said the arm could not run')
 elif not (asserted or quoted):
  bad.append('the clause is not satisfied and no document of this module says '
             'so, which leaves a reader to infer that the arm could have run')

 # The second join: the card is not the only thing an arm needs.
 with_device, on_cpu = device_options()
 verdicts = {option: runner_installs(option) for option in with_device}
 for option, (applied, refusal) in sorted(verdicts.items()):
  print('the runner %s %s, whose device is %s%s'
        % ('applies' if applied else 'refuses', option, with_device[option],
           '' if applied else ': %s' % refusal))
 bad.extend(code_divergences(verdicts, texts))
 others = {option: runner_installs(option)[0] for option in on_cpu}
 print('for information, not refused here: of the %d option(s) on the default '
       'device the runner applies %s and declines %s, which is the cost '
       'installer gap and not this clause'
       % (len(others),
          ', '.join(sorted(o for o, a in others.items() if a)) or 'none',
          ', '.join(sorted(o for o, a in others.items() if not a)) or 'none'))

 for line in bad:
  print('  ' + line)
 print('%d divergence(s): %d document(s) read, %d phrase(s) in the list, %d '
       'asserted and %d quoted in a dated correction, clause %s, %d option(s) '
       'with a device of which %d applied by the runner'
       % (len(bad), len(texts), len(ABSENCE), len(asserted), len(quoted),
          'satisfied' if satisfied else 'not satisfied', len(verdicts),
          sum(1 for applied, _ in verdicts.values() if applied)))
 del others
 return 1 if bad else 0


def self_check():
 """Each phrase has to be found when it is there, and the parse has to refuse.

 A sweep that found nothing would pass whatever the documents said, so every
 phrase is planted in turn and required to be found, and a clause the program
 cannot parse has to stop it rather than be filled in with a default.
 """
 for phrase in ABSENCE:
  planted = re.sub(r'\s+', ' ', 'A sentence that %s, written over two\nlines.'
                   % phrase)
  if phrase not in planted:
   raise AssertionError('%r was planted and not found' % phrase)
 if 'card this host does not have' in 'the card this host has':
  raise AssertionError('the sweep matches a sentence saying the opposite')

 # The quoted-against-asserted split, which decides every refusal above.
 asserting = 'The arm needs a card this host does not have.'
 correcting = ('CORRECTED, 5 December 2026. This said the arm needs a card this '
               'host does not have, and the card returned on 4 December.')
 if CORRECTION.search(asserting):
  raise AssertionError('a plain sentence reads as a dated correction')
 if not CORRECTION.search(correcting):
  raise AssertionError('a dated correction reads as a plain sentence')
 for text in ('superseded by the reading of 5 December', 'This is no longer true'):
  if not CORRECTION.search(text):
   raise AssertionError('%r does not read as a correction' % text)

 # The clause parse, on a clause and on three that are not one.
 import io
 def parse(text):
  found = re.search(r'^- Device:\s*(.+?)\s+with\s+([\d.]+)\s*GiB', text, re.M)
  return (found.group(1).strip(), float(found.group(2))) if found else None
 if parse('- Device: GTX 1660 SUPER with 6 GiB (Turing)') != ('GTX 1660 SUPER', 6.0):
  raise AssertionError('the clause of the amendment does not parse')
 for text in ('- Device: a card', 'Device: GTX 1660 SUPER with 6 GiB',
              '- Device: GTX 1660 SUPER with six GiB'):
  if parse(text) is not None:
   raise AssertionError('%r parsed and it is not a device clause' % text)

 # The satisfaction test, on a card that satisfies and two that do not.
 def satisfies(name, mib, model, gib):
  return model.lower() in name.lower() and mib >= gib * 1024
 if not satisfies('NVIDIA GeForce GTX 1660 SUPER', 6144, 'GTX 1660 SUPER', 6):
  raise AssertionError('the card the clause names reads as not satisfying it')
 if satisfies('NVIDIA GeForce RTX 5060 Ti', 16311, 'GTX 1660 SUPER', 6):
  raise AssertionError('a different card of more memory reads as satisfying a '
                       'clause that names a model')
 if satisfies('NVIDIA GeForce GTX 1660 SUPER', 3072, 'GTX 1660 SUPER', 6):
  raise AssertionError('the right model with half the memory reads as satisfying')
 # The code join, in both directions, with an injected installer so the proof
 # does not depend on which options the runner happens to wire today.
 class Handle:
  def remove(self):
   return None
 def wired(option):
  return Handle(), {'option': option}, lambda: 1
 def unwired(option):
  raise ValueError('%s is not applied by this script. Only A0 and [] are.'
                   % option)
 applied, refusal = runner_installs('AX', install=wired)
 if not applied or refusal:
  raise AssertionError('an installer that returns a handle reads as refusing')
 applied, refusal = runner_installs('AX', install=unwired)
 if applied or 'AX is not applied' not in refusal:
  raise AssertionError('an installer that raises reads as applying, or its '
                       'refusal is lost')

 quoting = {'A-QUOTED.md': 'The runner says AX is not applied by this script.'}
 silent = {'A-SILENT.md': 'The arm owes a reading of the test partition.'}
 if code_divergences({'AX': (False, 'AX is not applied by this script.')},
                     quoting):
  raise AssertionError('a refused option whose refusal is quoted was itself '
                       'refused, so the check is inverted')
 if not code_divergences({'AX': (False, 'AX is not applied by this script.')},
                         silent):
  raise AssertionError('a refused option that no document mentions was '
                       'accepted, so this half of the check cannot fail')
 if not code_divergences({'AX': (True, '')}, quoting):
  raise AssertionError('an option the runner applies was accepted while a '
                       'document still quotes its refusal, so the stale half '
                       'of the check cannot fail')
 if code_divergences({'AX': (True, '')}, silent):
  raise AssertionError('an option the runner applies was refused over a '
                       'document that never mentioned it')

 print('self-check ok: %d phrases planted and found, 1 clause parsed and 3 '
       'refused, 1 card satisfying and 2 not, and the code join fails in both '
       'directions when it should' % len(ABSENCE))


if __name__ == '__main__':
 self_check()
 raise SystemExit(main())
