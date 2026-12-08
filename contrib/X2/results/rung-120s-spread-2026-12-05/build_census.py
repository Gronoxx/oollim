#!/usr/bin/env python3
"""Collect every comparable 120 s reading of this module into one file.

 python3 build_census.py > census.json

Comparable means: a cost record of schema x2-cost-v1, the release or an option
with E1 applied, four threads, swap denied, with a completed 120 s rung. The
exclusions are declared in the output rather than applied silently, because the
point of the census is that a figure's spread depends on which readings a
document happens to sit beside.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)


CEILING_IN_LOG = re.compile(r'ceiling\s+[\d.]+\s*GiB\s+with\s+no\s+swap', re.I)


def swap_state(path, env):
 """Whether the process was denied swap, read from the record then from the log.

 This is the half that decides whether a peak is a peak. Without swap denied a
 resident peak is a lower bound, because pages can leave before the maximum is
 seen. The memory ceiling is the other half and it decides only whether the run
 survives, which is why a reading with no ceiling and swap denied is kept here.

 Never from the file name. The first version of this program asked whether the
 name contained "no-ceiling", so two readings of 19 November taken with no
 ceiling and no swap clause at all were kept, because nobody had put the
 condition in their names. They were the lowest reading of their option, and one
 of them was the only reading of the release below the 8 GiB target and the
 reason a published paragraph was blocked.

 Returns ('denied'|'permitted'|'unrecorded', how it was decided).
 """
 recorded = env.get('cgroup_memory_swap_max')
 if recorded is not None:
  if str(recorded).strip() == '0':
   return 'denied', 'the record reports cgroup memory.swap.max of 0'
  return 'permitted', ('the record reports cgroup memory.swap.max of %r'
                       % recorded)
 log = os.path.splitext(path)[0] + '.log'
 if os.path.isfile(log):
  with open(log, encoding='utf-8', errors='replace') as f:
   header = f.readline()
  if CEILING_IN_LOG.search(header):
   return 'denied', 'its log header names a ceiling with no swap'
  if 'ceiling' not in header.lower():
   return 'permitted', 'its log header names no ceiling and no swap clause'
  return 'unrecorded', 'its log header names a ceiling and says nothing of swap'
 return 'unrecorded', ('the record carries no cgroup memory.swap.max and there '
                       'is no log beside it')


# The host this census is built on, read from the committed block beside the
# results rather than written here, so a census built on another machine does
# not silently compare against this one's totals. host.committed_block answers
# which of several blocks is this host and refuses if none is.
#
# A HOST THAT CANNOT BE READ AT ALL IS NOT A HOST THAT IS NOT THIS ONE. On a
# machine without /proc/cpuinfo the reader cannot say which machine it is on,
# and the only part of this census that the answer enters is the two fields that
# count the readings by machine. There they are written as null with the reason
# beside them, so a reader can tell a census whose machine comparison was
# skipped from one that made it, and every other figure here still comes from
# the records. A machine that CAN be read and is none of the committed blocks
# still refuses, because that is a census compared against another machine's
# totals.
def this_host():
 sys.path.insert(0, os.path.dirname(RESULTS))
 import host as host_module
 try:
  host_module.read()
 except host_module.Unreadable as problem:
  return None, None, str(problem)
 block = host_module.committed_block(RESULTS)
 if isinstance(block, tuple):
  block = block[0]
 if isinstance(block, str):
  with open(block, encoding='utf-8') as f:
   block = json.load(f)
 memory = block.get('memory') or {}
 # The key is named, not searched for. The first version took the first key
 # containing "total" and got swap_total_gib, 11.88 GiB, which is a different
 # quantity and would have called a reading of this host a reading of the
 # other one.
 total = memory.get('total_gib', memory.get('mem_total_gib'))
 if 'swap' in str(total):
  raise SystemExit('the total memory must not be the swap total')
 if not block.get('digest') or total is None:
  raise SystemExit('the committed host block gives digest %r and total memory '
                   '%r, and this census compares every reading against both, '
                   'so it will not guess at either'
                   % (block.get('digest'), total))
 return block['digest'], float(total), None


THIS_HOST, THIS_HOST_TOTAL, HOST_UNREAD = this_host()


def main():
 kept, dropped = [], []
 # COUNTED, so a tree that does not hold the records can tell. This census is
 # built by reading every json file under results/ and keeping the cost
 # records among them. A published branch carries the directories the card
 # names and not every run the module ever took, so the same program there
 # scans far fewer files and would quietly build a smaller census. The count
 # goes in the output, and the checker beside this program compares it with
 # what the tree actually holds before deciding whether to rebuild at all.
 scanned = sorted(glob.glob(os.path.join(RESULTS, '**', '*.json'), recursive=True))
 for path in scanned:
  name = os.path.relpath(path, RESULTS)
  try:
   d = json.load(open(path))
  except Exception:
   continue
  if not isinstance(d, dict) or d.get('schema_version') != 'x2-cost-v1':
   continue
  env = d.get('environment') or {}
  runs = {r['audio_seconds']: r for r in d.get('runs', []) if r.get('peak_resident_gib')}
  why = None
  if d.get('e1_installed') is not True:
   why = 'the release memory hook is not installed, which is a different arm'
  elif env.get('threads') != 4:
   why = 'measured at %r threads' % env.get('threads')
  elif 120 not in runs:
   why = 'no completed 120 s rung'
  state, how = swap_state(path, env)
  if not why:
   if state == 'permitted':
    why = ('swap was permitted, so the peak is a lower bound and not a peak '
           '(%s)' % how)
   elif state == 'unrecorded':
    why = ('the swap state is not recorded, so this peak is not known to be a '
           'peak (%s)' % how)
  if why:
   at_120 = runs.get(120) or {}
   dropped.append({'record': name, 'why': why,
                   'peak_resident_gib': at_120.get('peak_resident_gib'),
                   'option': d.get('option'), 'swap_state': state,
                   'host_digest': d.get('host_digest'),
                   # Carried on the dropped rows too, because the auxiliary
                   # tier is built from them and counts the host of each. The
                   # first version set it only on the kept rows, so every
                   # dropped reading read as having no figure and the count of
                   # readings from the other configuration came back zero.
                   'memory_available_without_us_gib_before':
                       (at_120.get('machine_before') or {})
                       .get('memory_available_without_us_gib')})
   continue
  run = runs[120]
  before = run.get('machine_before') or {}
  kept.append({
      'record': name,
      'option': d.get('option'),
      'peak_resident_gib': run['peak_resident_gib'],
      'threads': env['threads'],
      'frames_at_120s': (d.get('recordings_verified') or {}).get('120', {}).get('frames'),
      'swap_in_use_mib_before': before.get('swap_in_use_mib'),
      'memory_available_gib_before': before.get('memory_available_gib'),
      'peak_before_work_gib': run.get('peak_before_work_kb', 0) / (1 << 20),
      'host_digest': d.get('host_digest'),
      # The host of a reading, from the record. Records of 2 December carry no
      # host block at all, and their machine_before reports more memory
      # available without us than this host has in total, so they are readings
      # of the other configuration of this machine. That is read from the
      # record rather than from the directory name or the date, and it is kept
      # here because the auxiliary tier below pools them with readings of this
      # host and a reader cannot see that from a spread.
      'memory_available_without_us_gib_before':
          before.get('memory_available_without_us_gib'),
      'swap_state': state, 'swap_state_read_from': how,
  })
 by_option = {}
 for row in kept:
  by_option.setdefault(row['option'], []).append(row['peak_resident_gib'])
 summary = {}
 for option, values in sorted(by_option.items()):
  summary[option] = {'readings': len(values), 'lowest': min(values),
                     'highest': max(values), 'spread': max(values) - min(values)}
 # The auxiliary summary: the kept readings together with those excluded only
 # because the swap state is not recorded. It is reported because the retake of
 # 5 December measured those same arms with swap denied and found the peaks
 # reproduce to about a thousandth, which is evidence that swap was denied in
 # them too and the field was simply not written. It is not the headline, because
 # evidence that a condition held is not a record of it holding.
 wider = {}
 # Which host each reading of the auxiliary tier came from, counted rather than
 # described. A record with no host block whose machine_before reports more
 # memory available without us than this host has in total is a reading of the
 # other configuration. THIS_HOST_TOTAL is read from the committed host block,
 # not written here as a literal.
 hosts = {}

 def note_host(option, row, into=None):
  if HOST_UNREAD:
   return
  bucket = (hosts if into is None else into).setdefault(
      option, {'with this digest': 0, 'with another': 0,
               'no host block, and above this host': 0,
               'no host block, and within it': 0})
  digest = row.get('host_digest')
  if digest:
   key = ('with this digest' if digest == THIS_HOST
          else 'with another')
  else:
   free = row.get('memory_available_without_us_gib_before')
   key = ('no host block, and above this host'
          if free is not None and free > THIS_HOST_TOTAL
          else 'no host block, and within it')
  bucket[key] += 1

 strict_hosts = {}
 for row in kept:
  wider.setdefault(row['option'], []).append(row['peak_resident_gib'])
  note_host(row['option'], row)
  note_host(row['option'], row, strict_hosts)
 for row in dropped:
  # Only those dropped SOLELY for the swap state. why is set by the first test
  # that fails, so a row carrying that reason passed every other one. The first
  # version of this tier filtered on swap_state instead, which let in records
  # dropped for having no memory hook and turned 3 readings into 22.
  if (row['why'].startswith('the swap state is not recorded')
          and row.get('peak_resident_gib')):
   wider.setdefault(row['option'], []).append(row['peak_resident_gib'])
   note_host(row['option'], row)
 with_unrecorded = {}
 for option, values in sorted(wider.items()):
  with_unrecorded[option] = {'readings': len(values), 'lowest': min(values),
                             'highest': max(values),
                             'spread': max(values) - min(values)}
 frames = {r['frames_at_120s'] for r in kept}
 json.dump({
     'schema_version': 'x2-rung-census-v1',
     'records_read': len(scanned),
     'what': 'every comparable 120 s reading held by this module on 5 December 2026',
     'comparable_means': ('schema x2-cost-v1, E1 installed, four threads, a '
                          'completed 120 s rung, and a ceiling with swap denied '
                          'read from the record or from the log beside it and '
                          'never from the file name'),
     'all_readings_use_the_same_recording': len(frames) == 1,
     'frames_at_120s': sorted(f for f in frames if f is not None),
     'readings': kept,
     'excluded': dropped,
     'by_option': summary,
     'by_option_including_unrecorded_swap': with_unrecorded,
     'hosts_in_that_wider_tier': None if HOST_UNREAD else hosts,
     'hosts_in_the_headline_tier': None if HOST_UNREAD else strict_hosts,
     'what_the_host_counts_mean':
         ('The readings of this build were not counted by machine: %s. The two '
          'counts are null here, the census committed beside this program '
          'carries them as the machine that measured read them, and every '
          'other figure in this census is from the records.' % HOST_UNREAD)
         if HOST_UNREAD else
         ('A reading with no host block whose machine_before reports more '
          'memory available without us than this host has in total, %.2f GiB '
          'from the committed block, is a reading of the other configuration '
          'of this machine. The wider tier therefore pools two '
          'configurations, which contrib/X2/AMENDMENT-14.md allows for a '
          'memory figure and only with the retake that measured it: 46 of 46 '
          'feature digests identical and the arm nearest the ceiling 9.351 '
          'against 9.354 GiB. It does not allow it for a time figure.'
          % THIS_HOST_TOTAL),
 }, sys.stdout, indent=1, sort_keys=True)
 print()
 return 0


if __name__ == '__main__':
 raise SystemExit(main())
