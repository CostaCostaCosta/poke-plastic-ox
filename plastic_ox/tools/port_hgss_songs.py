#!/usr/bin/env python3
"""Port HGSS songs from the pokehns-expansion donor into Plastic Ox with a trimmed voicegroup.

The donor plays every HGSS song through voicegroup229 ("HGSS main") and its
sub-voicegroups (old-style voicegroupNNN / KeySplitTableNN). Programs past the
end of voicegroup229 wrap into the voicegroups that follow it in memory, and so
do drum notes past the end of a drumset. This tool resolves that memory order,
scans the MIDIs for the (program, note) pairs they actually play, and emits:

  sound/voicegroups/<name>.inc             main voicegroup (unused slots = square placeholders)
  sound/voicegroups/keysplits/<name>.inc   keysplit sub-voicegroups (only used samples)
  sound/voicegroups/drumsets/<name>.inc    drumsets (only used notes)
  sound/keysplit_tables.inc                appended keysplit tables
  sound/direct_sound_data.inc              appended entries for samples not already present
  sound/direct_sound_samples/*.wav         copied donor samples

Usage: port_hgss_songs.py --donor DIR --name hg_legend song.mid [song.mid ...]
(Re-running is not idempotent for the appended files; run once per import.)
"""
import argparse, os, re, shutil, struct, sys

PLACEHOLDER = "\tvoice_square_1 60, 0, 0, 2, 0, 0, 15, 0"


def read_midi_notes(path):
    """Return {program: set(notes)} for every note-on in the file."""
    data = open(path, "rb").read()
    assert data[:4] == b"MThd", path
    hlen = struct.unpack(">I", data[4:8])[0]
    ntrks = struct.unpack(">H", data[10:12])[0]
    pos = 8 + hlen
    used = {}
    for _ in range(ntrks):
        assert data[pos:pos + 4] == b"MTrk"
        tlen = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        p, end = pos + 8, pos + 8 + tlen
        prog = {}
        status = 0
        while p < end:
            while data[p] & 0x80:  # delta
                p += 1
            p += 1
            b = data[p]
            if b & 0x80:
                status = b
                p += 1
            if status == 0xFF:
                p += 1
                ln = 0
                while True:
                    c = data[p]; p += 1
                    ln = (ln << 7) | (c & 0x7F)
                    if not c & 0x80:
                        break
                p += ln
                continue
            if status in (0xF0, 0xF7):
                ln = 0
                while True:
                    c = data[p]; p += 1
                    ln = (ln << 7) | (c & 0x7F)
                    if not c & 0x80:
                        break
                p += ln
                continue
            kind, ch = status & 0xF0, status & 0x0F
            if kind in (0xC0, 0xD0):
                if kind == 0xC0:
                    prog[ch] = data[p]
                p += 1
            else:
                a, v = data[p], data[p + 1]
                p += 2
                if kind == 0x90 and v > 0:
                    used.setdefault(prog.get(ch, 0), set()).add(a)
        pos = end
    return used


def parse_donor(donor):
    """Voicegroups in memory order: list of (name, [entry lines]); and keysplit tables."""
    order = []
    for line in open(os.path.join(donor, "sound/voice_groups.inc")):
        m = re.match(r'\s*\.include "(sound/voicegroups/[^"]+)"', line)
        if m:
            order.append(m.group(1))
    groups = []  # flat list of (group_name, line)
    starts = {}
    for inc in order:
        name = None
        for line in open(os.path.join(donor, inc)):
            s = line.split("@")[0].rstrip() if not line.lstrip().startswith("@") else ""
            m = re.match(r"(\w+)::", s.strip())
            if m:
                name = m.group(1)
                starts[name] = len(groups)
                continue
            if s.strip().startswith("voice_"):
                groups.append((name, s.strip()))
    tables = {}
    cur = None
    for line in open(os.path.join(donor, "sound/keysplit_tables.inc")):
        m = re.match(r"\.set (KeySplitTable\d+), \. - (\d+)", line)
        if m:
            cur = tables.setdefault(m.group(1), {})
            note = int(m.group(2))
            continue
        m = re.match(r"\s*\.byte (\d+)", line)
        if m and cur is not None:
            cur[note] = int(m.group(1))
            note += 1
        elif line.strip() and not line.strip().startswith("@"):
            cur = None
    return groups, starts, tables


def entry_at(groups, starts, group, index):
    return groups[starts[group] + index][1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--donor", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--voicegroup", default="voicegroup229")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--source", default="pokehns-expansion")
    ap.add_argument("midis", nargs="+")
    a = ap.parse_args()

    groups, starts, tables = parse_donor(a.donor)
    used = {}
    for mid in a.midis:
        for prog, notes in read_midi_notes(mid).items():
            used.setdefault(prog, set()).update(notes)

    main_lines = []
    ks_out, drum_out, ks_tables = [], [], []
    samples = []

    def note_sample(line):
        m = re.search(r"DirectSoundWaveData_(\w+)", line)
        if m and m.group(1) not in samples:
            samples.append(m.group(1))

    def sub_entry(group, idx):
        line = entry_at(groups, starts, group, idx)
        if not re.match(r"voice_(directsound|square|programmable|noise)", line):
            sys.exit(f"nested keysplit at {group}[{idx}]: {line}")
        note_sample(line)
        return "\t" + line

    nk = nd = 0
    for prog in range(max(used) + 1):
        if prog not in used:
            main_lines.append(PLACEHOLDER)
            continue
        line = entry_at(groups, starts, a.voicegroup, prog)
        m_ks = re.match(r"voice_keysplit (\w+), (\w+)", line)
        m_all = re.match(r"voice_keysplit_all (\w+)", line)
        if m_ks:
            sub, tab = m_ks.groups()
            table = tables[tab]
            idxs = sorted({table.get(n, 0) for n in used[prog]})
            nk += 1
            kname = f"{a.name}_{nk}"
            ks_out.append(f"@ program {prog}: donor {sub} / {tab}\nvoice_group {kname}_keysplit")
            for i in range(max(idxs) + 1):
                ks_out.append(sub_entry(sub, i) if i in idxs else PLACEHOLDER)
            ks_out.append("")
            # keysplit table over the full donor range, run-length encoded
            lo, hi = min(table), max(table)
            tl = [f"keysplit {kname}, {lo}" if lo else f"keysplit {kname}"]
            cur = table[lo]
            for n in range(lo + 1, hi + 2):
                v = table.get(n)
                if v != cur:
                    tl.append(f"\tsplit {cur}, {n}")
                    cur = v
            ks_tables.append("\n".join(tl))
            main_lines.append(f"\tvoice_keysplit voicegroup_{kname}_keysplit, keysplit_{kname}")
        elif m_all:
            sub = m_all.group(1)
            notes = sorted(used[prog])
            nd += 1
            dname = f"{a.name}_drumset{nd if nd > 1 else ''}"
            drum_out.append(f"@ program {prog}: donor {sub}, notes {notes[0]}-{notes[-1]}")
            drum_out.append(f"voice_group {dname}, {notes[0]}")
            for n in range(notes[0], notes[-1] + 1):
                drum_out.append(sub_entry(sub, n) if n in notes else PLACEHOLDER)
            drum_out.append("")
            main_lines.append(f"\tvoice_keysplit_all voicegroup_{dname}")
        else:
            note_sample(line)
            main_lines.append("\t" + line)

    R = lambda *p: os.path.join(a.repo, *p)
    hdr = f"@ Plastic Ox: {a.name}, trimmed from {a.source} {a.voicegroup} (HGSS) by plastic_ox/tools/port_hgss_songs.py\n"
    open(R("sound/voicegroups", a.name + ".inc"), "w").write(hdr + f"voice_group {a.name}\n" + "\n".join(main_lines) + "\n")
    if ks_out:
        open(R("sound/voicegroups/keysplits", a.name + ".inc"), "w").write(hdr + "\n" + "\n".join(ks_out))
    if drum_out:
        open(R("sound/voicegroups/drumsets", a.name + ".inc"), "w").write(hdr + "\n".join(drum_out))
    with open(R("sound/keysplit_tables.inc"), "a") as f:
        f.write(f"\n@ Plastic Ox: {a.name} ({a.source} HGSS)\n" + "\n\n".join(ks_tables) + "\n")
    vgi = open(R("sound/voice_groups.inc")).read()
    adds = []
    if drum_out:
        adds.append(f'.include "sound/voicegroups/drumsets/{a.name}.inc"')
    if ks_out:
        adds.append(f'.include "sound/voicegroups/keysplits/{a.name}.inc"')
    adds.append(f'.include "sound/voicegroups/{a.name}.inc"')
    vgi = vgi.rstrip("\n") + "\n" + "\n".join(adds) + "\n"
    open(R("sound/voice_groups.inc"), "w").write(vgi)

    dsd = open(R("sound/direct_sound_data.inc")).read()
    new = [s for s in samples if f"DirectSoundWaveData_{s}::" not in dsd]
    if new:
        block = [f"\n@ Plastic Ox: {a.name}. Source: {a.source} (HGSS samples)"]
        for s in new:
            src = os.path.join(a.donor, "sound/direct_sound_samples", s + ".wav")
            shutil.copyfile(src, R("sound/direct_sound_samples", s + ".wav"))
            block.append(f"\t.align 2\nDirectSoundWaveData_{s}::\n\t.incbin \"sound/direct_sound_samples/{s}.bin\"\n")
        open(R("sound/direct_sound_data.inc"), "a").write("\n".join(block))
    print(f"programs used: {sorted(used)}")
    print(f"samples referenced: {len(samples)}, newly imported: {len(new)}: {' '.join(new)}")


if __name__ == "__main__":
    main()
