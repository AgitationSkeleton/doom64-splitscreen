"""dmseal.py -- find deathmatch-blocking triggers in Doom 64 maps.

Reads the MAPnn lumps of an N64 DOOM64.WAD (compressed map WADs, via tools/mapconv) and, for every map,
classifies each triggerable sector action (line specials and MACROS entries) by what it leaves behind:

  TEMP   the sector comes back to where it was (raise doors, down-wait-up lifts, crushers that rise again)
  OPEN   it stays more open (ceiling up / floor down): a door that opens and stays open, a wall that lowers
  SEAL   it stays more closed (ceiling down / floor up): a door that shuts and stays shut, bars, a lift that goes
         up and stays, a raised floor, a lowered ceiling

It then floods the sector graph (two-sided, non-blocking lines; 64 units of headroom, 24-unit steps, drops of any
height; teleporter lines) from the deathmatch and player starts and reports:

  * SEAL actions that cut sectors off (unreachable from the starts, or reachable but with no way back), measured
    against the map with every OPEN action already applied (the most open state players can reach);
  * OPEN actions that nevertheless cut sectors off (a floor that sinks and strands a ledge): the engine rule
    (p_dmfix.c: revert anything left more closed than its most open resting state) does not undo those, so they
    need a per-map override;
  * triggers that can never fire in deathmatch (monster-death / pickup triggers on things that deathmatch does not
    spawn: monsters with the default Monsters setting, keys, MTF_NODEATHMATCH things) and what they would open;
  * sectors that are trapped even in the most open state (one-way teleporters, drops with no way back).

Usage:  python tools/dmfix/dmseal.py <DOOM64.WAD> [--maps MAP01,MAP02] [--out docs/DM_TRIGGERS.md]

Pure standard library + tools/mapconv. ROM data is read only; the report holds map numbers, line/sector indices and
heights, no game data.
"""
import argparse
import os
import re
import sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mapconv"))
from mapconv.wad import Wad          # noqa: E402
from mapconv.n64map import N64Map    # noqa: E402

PLAYER_H = 64       # mobjinfo[MT_PLAYER].height
STEP = 24
MLU_MACRO, MLU_RED, MLU_BLUE, MLU_YELLOW = 0x100, 0x200, 0x400, 0x800
MLU_CROSS, MLU_SHOOT, MLU_USE, MLU_REPEAT = 0x1000, 0x2000, 0x4000, 0x8000
ML_BLOCKING, ML_TWOSIDED = 1, 4
MTF_MULTI, MTF_SPAWN, MTF_ONTOUCH, MTF_ONDEATH, MTF_NODM = 16, 32, 64, 128, 1024
EXITS = (52, 124)
# per-map overrides in doom64/p_dmfix.c (dm_overrides): sector tags whose floor goes back to its map-start height
OVERRIDES = {"MAP21": {27}}
TELEPORTS = (39, 249)


def mask(sp):
    return sp & 0xFF if not (sp & MLU_MACRO) else (sp & 0xFF) + 256


# ------------------------------------------------------------------ doominfo.c: doomednum -> flags
def load_info(src):
    txt = open(src, encoding="latin1").read()
    info = {}
    for m in re.finditer(r"\{\s*/\*\s*(MT_\w+)\s*\*/(.*?)\n\s*\},", txt, re.S):
        name, body = m.group(1), m.group(2)
        num = int(re.search(r"(-?\d+),\s*/\*\s*doomednum", body).group(1))
        fl = re.search(r"\n\s*([^\n]*?),?\s*/\*\s*flags\s*\*/", body).group(1)
        info[num] = (name, fl)
    return info


# ------------------------------------------------------------------ map geometry helpers
class Geo:
    def __init__(self, m):
        self.m = m
        ns = len(m.sectors)
        self.floor0 = [s.floorh for s in m.sectors]
        self.ceil0 = [s.ceilh for s in m.sectors]
        self.nbr = [set() for _ in range(ns)]
        self.slines = [[] for _ in range(ns)]
        self.portals = []          # (line index, sector a, sector b)
        for i, l in enumerate(m.lines):
            a = m.sides[l.side0].sector if l.side0 >= 0 else None
            b = m.sides[l.side1].sector if l.side1 >= 0 else None
            if a is not None:
                self.slines[a].append(i)
            if b is not None and b != a:
                self.slines[b].append(i)
            if a is not None and b is not None and a != b:
                self.nbr[a].add(b)
                self.nbr[b].add(a)
                if not (l.flags & ML_BLOCKING):
                    self.portals.append((i, a, b))
        self.bytag = defaultdict(list)
        for i, s in enumerate(m.sectors):
            if s.tag:
                self.bytag[s.tag].append(i)

    def front(self, li):
        l = self.m.lines[li]
        return self.m.sides[l.side0].sector if l.side0 >= 0 else None

    def back(self, li):
        l = self.m.lines[li]
        return self.m.sides[l.side1].sector if l.side1 >= 0 else None

    def point_sector(self, x, y):
        m = self.m
        n = len(m.nodes) - 1
        child = n
        if n < 0:
            return 0
        while True:
            nd = m.nodes[child]
            left = nd.dy * (x - nd.x)
            right = (y - nd.y) * nd.dx
            side = 0 if right < left else 1
            c = nd.children[side]
            if c & 0x8000:
                ss = c & 0x7FFF
                seg = m.segs[m.ssectors[ss][1]]
                l = m.lines[seg.line]
                sd = l.side1 if seg.side else l.side0
                return m.sides[sd].sector
            child = c


def surround(g, s, F, C, kind):
    vals = [F[o] if kind[0] == "f" else C[o] for o in g.nbr[s]]
    if kind == "flow":
        return min([F[s]] + vals)
    if kind == "fhigh":
        return max([-500] + vals)
    if kind == "clow":
        return min(vals) if vals else C[s]
    if kind == "chigh":
        return max(vals) if vals else C[s]
    if kind == "fnext":
        up = [v for v in vals if v > F[s]]
        return min(up) if up else F[s]


# special -> function(g, sector, F, C, mi) -> (newfloor, newceil, kind) with kind TEMP/PERM/NONE
def effect(sp, g, s, F, C, mi):
    f, c = F[s], C[s]
    lcs = lambda: surround(g, s, F, C, "clow")  # noqa: E731
    if sp in (1, 4, 108, 117):                                  # raise doors: open, wait, close
        return f, c, "TEMP"
    if sp in (31, 118):                                         # manual open-and-stay: floor drops too
        lf = surround(g, s, F, C, "flow")
        return (lf + 4 if lf != f else f), lcs() - 4, "PERM"
    if sp in (2, 109):                                          # open and stay
        return f, lcs() - 4, "PERM"
    if sp in (3, 110):                                          # close and stay
        return f, f, "PERM"
    if sp == 16:                                                # close for 30 s, then open
        return f, c, "TEMP"
    if sp in (5, 56):
        d = min(lcs(), c) - (8 if sp == 56 else 0)
        return d, c, "PERM"
    if sp in (19, 36):
        d = surround(g, s, F, C, "fhigh")
        if sp == 36 and d != f:
            d += 8
        return d, c, "PERM"
    if sp in (37, 38):
        return surround(g, s, F, C, "flow"), c, "PERM"
    if sp in (58, 59):
        return f + 24, c, "PERM"
    if sp == 119:
        return surround(g, s, F, C, "fnext"), c, "PERM"
    if sp in (212, 228, 229):
        return f + mi, c, "PERM"
    if sp in (244, 247):
        return mi, c, "PERM"
    if sp in (6, 25, 141, 232, 53):                             # crushers / perpetual lift
        return f, c, "TEMP"
    if sp in (43,):
        return f, f, "PERM"
    if sp in (44,):
        return f, f + 8, "PERM"
    if sp in (210, 226, 227):
        return f, c + mi, "PERM"
    if sp in (245, 252):
        return f, mi, "PERM"
    if sp in (10, 121, 122, 123, 236, 237, 238, 239):           # lifts that come back
        return f, c, "TEMP"
    if sp == 22:
        return surround(g, s, F, C, "fnext"), c, "PERM"
    if sp in (66, 67):
        return f + (24 if sp == 66 else 32), c, "PERM"
    if sp == 214:
        return f + mi, c + mi, "PERM"
    if sp == 241:
        return f - mi, c + mi, "PERM"
    return None


def stairs(g, s, F, size):
    """EV_BuildStairs: sectors raised and their final floors."""
    m = g.m
    out = [(s, F[s] + size)]
    tex = m.sectors[s].floorpic
    h = F[s] + size
    seen = {s}
    cur = s
    while True:
        nxt = None
        for li in g.slines[cur]:
            l = m.lines[li]
            if not (l.flags & ML_TWOSIDED) or g.front(li) != cur:
                continue
            b = g.back(li)
            if b is None or m.sectors[b].floorpic != tex:
                continue
            h += size
            if b in seen:
                continue
            nxt = b
            break
        if nxt is None:
            return out
        seen.add(nxt)
        out.append((nxt, h))
        cur = nxt


def resolve(g, sp, tag, line, F, C, mi):
    if sp in (1, 31, 117, 118) and line is not None:
        b = g.back(line)
        targets = [b] if b is not None else []
    else:
        targets = g.bytag.get(tag, [])
    out = []
    if sp in (8, 100):
        for s in targets:
            for s2, h in stairs(g, s, F, 8 if sp == 8 else 16):
                out.append((s2, h, C[s2], "PERM"))
        return out
    for s in targets:
        e = effect(sp, g, s, F, C, mi)
        if e:
            out.append((s, e[0], e[1], e[2]))
    return out


# ------------------------------------------------------------------ reachability
def graph(g, F, C, teleports):
    lifts = getattr(g, "lifts", ())
    edges = defaultdict(list)
    for li, a, b in g.portals:
        for x, y in ((a, b), (b, a)):
            top = min(C[x], C[y])
            bot = max(F[x], F[y])
            if top - bot < PLAYER_H or C[y] - F[y] < PLAYER_H:
                continue
            if F[y] - F[x] > STEP and x not in lifts and y not in lifts:
                continue
            edges[x].append(y)
    for a, b in teleports:
        edges[a].append(b)
    return edges


def bfs(edges, starts):
    seen = set(starts)
    q = deque(starts)
    while q:
        x = q.popleft()
        for y in edges.get(x, ()):
            if y not in seen:
                seen.add(y)
                q.append(y)
    return seen


def reach(g, F, C, starts, teleports):
    """core = the part of the map in play: the strongly connected set of sectors (you can get from any of them to
    any other) holding the most starts, then the most sectors. trapped = sectors you can get into from the core but
    not back out of."""
    edges = graph(g, F, C, teleports)
    rev = defaultdict(list)
    for x, ys in edges.items():
        for y in ys:
            rev[y].append(x)
    best, bestkey = set(), None
    done = set()
    for st in starts:
        if st in done:
            continue
        comp = bfs(edges, [st]) & bfs(rev, [st])
        done |= comp
        key = (sum(1 for x in starts if x in comp), len(comp))
        if bestkey is None or key > bestkey:
            best, bestkey = comp, key
    fwd = bfs(edges, list(best))
    return best, fwd - best


def reach_from(g, F, C, core, starts, moved, teleports):
    """after a change: the strongly connected set holding a start of 'core' that the change did not move"""
    anchor = [x for x in starts if x in core and x not in moved] or [x for x in core if x not in moved][:1]
    if not anchor:
        return set(), set()
    edges = graph(g, F, C, teleports)
    rev = defaultdict(list)
    for x, ys in edges.items():
        for y in ys:
            rev[y].append(x)
    comp = bfs(edges, anchor[:1]) & bfs(rev, anchor[:1])
    return comp, bfs(edges, list(comp)) - comp


# ------------------------------------------------------------------ actions
class Action:
    def __init__(self, src, sp, tag, trig, line=None, macro=None):
        self.src, self.sp, self.tag, self.trig, self.line, self.macro = src, sp, tag, trig, line, macro
        self.changes = []          # (sector, newfloor, newceil, kind)
        self.tempsps = {}

    def label(self):
        return "%s sp%d tag%d" % (self.src, self.sp, self.tag)


def trig_desc(l):
    t = []
    sp = l.special
    if sp & MLU_CROSS:
        t.append("walk")
    if sp & MLU_USE:
        t.append("use")
    if sp & MLU_SHOOT:
        t.append("shoot")
    if not t:
        t.append("tag-only")
    if sp & MLU_REPEAT:
        t.append("repeat")
    keys = [k for k, b in (("red", MLU_RED), ("blue", MLU_BLUE), ("yellow", MLU_YELLOW)) if sp & b]
    if keys:
        t.append("key:" + "/".join(keys))
    return ",".join(t)


def analyse(name, m, info):
    g = Geo(m)
    F, C = g.floor0[:], g.ceil0[:]

    # starts and teleports
    starts, dmstarts = [], 0
    p1 = None
    dest = {}
    for t in m.things:
        if t.type == 11 or t.type in (1, 2, 3, 4):
            starts.append(g.point_sector(t.x, t.y))
            dmstarts += t.type == 11
            if t.type == 1 and p1 is None:
                p1 = g.point_sector(t.x, t.y)
        if t.type == 14:
            dest[t.tid] = g.point_sector(t.x, t.y)
    starts = [p1] + sorted(set(starts) - {p1})
    teleports = []
    one_way_tp = []
    for i, l in enumerate(m.lines):
        if mask(l.special) in TELEPORTS and (l.special & (MLU_CROSS | MLU_USE)) and l.tag in dest:
            fs = g.front(i)
            if fs is not None:
                teleports.append((fs, dest[l.tag]))

    # exit macros
    exitmac = set()
    for mi, mac in enumerate(m.macros):
        if any(mask(sp) in EXITS for _id, _tg, sp in mac):
            exitmac.add(mi)

    # actions from lines
    acts = []
    for i, l in enumerate(m.lines):
        sp = mask(l.special)
        if not sp:
            continue
        if sp >= 256:
            continue
        a = Action("L%d" % i, sp, l.tag, trig_desc(l), line=i)
        acts.append(a)
    # actions from macros
    macro_lines = defaultdict(list)
    for i, l in enumerate(m.lines):
        sp = mask(l.special)
        if sp >= 256:
            macro_lines[sp - 256].append(i)
    # resolve sector changes of single lines
    for a in acts:
        a.changes = resolve(g, a.sp, a.tag, a.line, F, C, 0)

    # macros: run each one's steps in order on a copy of the heights; the net change per sector is what counts
    for mi, mac in enumerate(m.macros):
        integer = 0
        WF, WC = F[:], C[:]
        temp = {}
        touched = []
        loop = False
        sps = []
        for k, (_id, tag, sp) in enumerate(mac[:-1] if len(mac) > 1 else mac):
            sp = mask(sp)
            sps.append(sp)
            if sp == 204:
                integer = tag
                continue
            if sp == 246:
                loop = True
            for s2, nf, nc, kind in resolve(g, sp, tag, None, WF, WC, integer):
                if s2 not in touched:
                    touched.append(s2)
                if kind == "TEMP":
                    temp.setdefault(s2, sp)
                else:
                    WF[s2], WC[s2] = nf, nc
                    temp.pop(s2, None)
        a = Action("M%d" % mi, 256 + mi, 0, "macro", macro=mi)
        a.sps = sps
        a.loop = loop
        for s2 in touched:
            if s2 in temp:
                a.changes.append((s2, F[s2], C[s2], "TEMP"))
                a.tempsp = temp[s2]
            elif loop:
                a.changes.append((s2, WF[s2], WC[s2], "TEMP"))
            else:
                a.changes.append((s2, WF[s2], WC[s2], "PERM"))
        for s2 in temp:
            pass
        a.tempsps = temp
        acts.append(a)

    F0, C0 = g.floor0, g.ceil0

    def classify(s, nf, nc, kind):
        if kind == "TEMP":
            return "TEMP"
        if nf == F0[s] and nc == C0[s]:
            return "NONE"
        if nc < C0[s] or nf > F0[s]:
            if nc > C0[s] or nf < F0[s]:
                return "MIXED"
            return "SEAL"
        return "OPEN"

    # orphan triggers: things deathmatch does not spawn whose death/pickup would fire a tag
    orphan_tags = {}
    live_tags = set()
    for t in m.things:
        if not t.tid or not (t.options & (MTF_ONTOUCH | MTF_ONDEATH)):
            continue
        nm, fl = info.get(t.type, ("?", ""))
        skipped = (t.options & MTF_NODM) or "MF_COUNTKILL" in fl or "MF_NOTDMATCH" in fl
        if skipped:
            orphan_tags.setdefault(t.tid, set()).add(nm)
        else:
            live_tags.add(t.tid)
    for tg in live_tags:
        orphan_tags.pop(tg, None)
    orphan_act = set()
    for tg in orphan_tags:
        for i, l in enumerate(m.lines):
            if l.tag == tg and l.special:
                sp = mask(l.special)
                if sp >= 256:
                    for a in acts:
                        if a.macro == sp - 256:
                            orphan_act.add(a)
                else:
                    for a in acts:
                        if a.line == i:
                            orphan_act.add(a)
                break     # P_ActivateLineByTag uses the first line with the tag

    # doors that open and close again (raise doors) count as open for reachability; lifts that come back
    # can be ridden either way (no step limit in or out of them)
    g.lifts = set()
    tempopen = {}
    tempfloor = {}
    for a in acts:
        for s, nf, nc, kind in a.changes:
            if kind != "TEMP":
                continue
            sp = a.tempsps.get(s, 0) if a.macro is not None else a.sp
            if sp in (1, 4, 108, 117, 16):
                tempopen[s] = max(tempopen.get(s, C[s]), surround(g, s, F, C, "clow") - 4)
                if sp in (1, 117) and a.macro is None:     # EV_VerticalDoor lowers the door floor as well
                    lf = surround(g, s, F, C, "flow")
                    tempfloor[s] = lf + 4 if lf != F[s] else F[s]
            elif sp in (10, 121, 122, 123, 236, 237, 238, 239, 53):
                g.lifts.add(s)
    for s, c in tempopen.items():
        C[s] = max(C[s], c)
    for s, f in tempfloor.items():
        F[s] = min(F[s], f)
    # most open state: apply every OPEN change (lowest floor, highest ceiling seen)
    FO, CO = F[:], C[:]
    for a in acts:
        for s, nf, nc, kind in a.changes:
            cl = classify(s, nf, nc, kind)
            if cl in ("OPEN", "MIXED"):
                FO[s] = min(FO[s], nf)
                CO[s] = max(CO[s], nc)
    base_r, base_t = reach(g, F, C, starts, teleports)
    open_r, open_t = reach(g, FO, CO, starts, teleports)
    # most open state without the orphan triggers (what deathmatch can really reach without the fix)
    FN, CN = F[:], C[:]
    for a in acts:
        if a in orphan_act:
            continue
        for s, nf, nc, kind in a.changes:
            if classify(s, nf, nc, kind) in ("OPEN", "MIXED"):
                FN[s] = min(FN[s], nf)
                CN[s] = max(CN[s], nc)
    noorph_r, _ = reach(g, FN, CN, starts, teleports)

    # sectors moved by a repeatable trigger (repeat line, or repeat line starting a macro): reversible by design,
    # the engine leaves them alone
    reptrig = set()
    for i, l in enumerate(m.lines):
        if not (l.special & MLU_REPEAT):
            continue
        sp = mask(l.special)
        for a in acts:
            if (sp >= 256 and a.macro == sp - 256) or (sp < 256 and a.line == i):
                reptrig.update(x[0] for x in a.changes)
    seals = []
    for a in acts:
        secs = [x[0] for x in a.changes if classify(*x) == "SEAL" and x[0] not in reptrig]
        if not secs or a.sp in EXITS:
            continue
        if a.macro is not None:
            ls = macro_lines.get(a.macro, [])
            trig = "(macro %d, %s)" % (a.macro + 256, ("line %d %s" % (ls[0], trig_desc(m.lines[ls[0]]))) if ls else "tag-only")
        else:
            trig = "(line %d sp %d %s)" % (a.line, a.sp, a.trig)
        seals.append((a.src, trig, secs))
    rows = []
    for a in acts:
        if a.sp in EXITS:
            continue
        seal = [(s, nf, nc) for s, nf, nc, k in a.changes if classify(s, nf, nc, k) == "SEAL"]
        opn = [(s, nf, nc) for s, nf, nc, k in a.changes if classify(s, nf, nc, k) in ("OPEN", "MIXED")]
        cut = trapped = set()
        kind = None
        if seal:
            F2, C2 = FO[:], CO[:]
            for s, nf, nc in seal:
                F2[s] = max(F2[s], nf)
                C2[s] = min(C2[s], nc)
            r, t = reach_from(g, F2, C2, open_r, starts, set(x[0] for x in seal), teleports)
            cut, trapped = open_r - r, (t - open_t)
            kind = "SEAL"
        if opn and not (cut or trapped):
            # does this opening action strand anything on its own? (sinking floors)
            F2, C2 = FO[:], CO[:]
            r0, t0 = open_r, open_t
            F3, C3 = F[:], C[:]
            for s, nf, nc in opn:
                F3[s], C3[s] = min(F3[s], nf), max(C3[s], nc)
            ra, ta = base_r, base_t
            rb, tb = reach_from(g, F3, C3, base_r, starts, set(x[0] for x in opn), teleports)
            lost = ra - rb
            if lost:
                cut, trapped = lost, set()
                kind = "OPEN-STRANDS"
        if kind:
            mine = set(s for s, _, _ in (seal or opn))
            cut = set(cut) - mine
            trapped = set(trapped) - mine
        if kind and (cut or trapped):
            secs = sorted(s for s, _, _ in (seal or opn))
            if all(x in reptrig for x in secs):
                kind += "/repeatable"
            rows.append((a, kind, secs, sorted(cut), sorted(trapped)))

    return {
        "name": name, "nsec": len(m.sectors), "nlines": len(m.lines), "nmacros": len(m.macros),
        "dmstarts": dmstarts, "starts": starts, "teleports": len(teleports),
        "base_reach": len(base_r), "open_reach": len(open_r), "noorph_reach": len(noorph_r),
        "open_trapped": sorted(open_t), "stranded": sorted(set(starts) - open_r), "rows": rows, "acts": acts, "classify": classify,
        "orphans": orphan_tags, "orphan_acts": orphan_act, "macro_lines": macro_lines,
        "exitmac": exitmac, "geo": g, "seals": seals, "FO": FO, "CO": CO, "tps": teleports,
    }


def describe(res):
    out = []
    n = res["name"]
    rows = res["rows"]
    acts = res["acts"]
    cls = res["classify"]
    counts = defaultdict(int)
    for a in acts:
        for s, nf, nc, k in a.changes:
            counts[cls(s, nf, nc, k)] += 1
    out.append("### %s\n" % n)
    out.append("%d sectors, %d lines, %d macros, %d DM starts, %d teleporter lines. Sector actions: %s." % (
        res["nsec"], res["nlines"], res["nmacros"], res["dmstarts"], res["teleports"],
        ", ".join("%s %d" % (k, counts[k]) for k in ("TEMP", "OPEN", "SEAL", "MIXED") if counts[k])))
    out.append("Sectors in play (the connected part holding the most starts): %d at map start, %d with every opening applied%s.\n" % (
        res["base_reach"], res["open_reach"],
        "" if res["noorph_reach"] == res["open_reach"] else
        " (%d without the triggers deathmatch cannot fire)" % res["noorph_reach"]))
    if rows:
        out.append("| action | trigger | what | sectors | cut off | trapped | engine |")
        out.append("|---|---|---|---|---|---|---|")
        for a, kind, secs, cut, trap in rows:
            if a.macro is not None:
                lines = res["macro_lines"].get(a.macro, [])
                trig = "macro %d (lines %s)" % (a.macro + 256, ",".join(map(str, lines[:4])) or "tag-only")
                if a.macro + 256 and lines:
                    trig += " " + trig_desc(res["geo"].m.lines[lines[0]])
            else:
                trig = "line %d %s" % (a.line, a.trig)
            eng = {"SEAL": "revert + re-arm", "OPEN-STRANDS": "not handled (see notes)"}.get(
                kind, "left alone (repeatable trigger)")
            otags = OVERRIDES.get(res["name"], set())
            hit = sorted(set(res["geo"].m.sectors[x[0]].tag for x in a.changes) & otags)
            if hit:
                eng = "override: dm_overrides tag %s" % ",".join(map(str, hit))
            def short(v):
                return ",".join(map(str, v[:8])) + ("..(%d)" % len(v) if len(v) > 8 else "")
            what = ("sp %d" % a.sp) if a.macro is None else ("macro%s" % (" (loops)" if a.loop else ""))
            out.append("| %s | %s | %s %s | %s | %s | %s | %s |" % (
                a.src, trig, what, kind, short(secs), short(cut) or "-", short(trap) or "-", eng))
        out.append("")
    else:
        out.append("No blocking triggers found.\n")
    seals = res["seals"]
    if seals:
        out.append("Sealing actions (leave sectors more closed than they started; one-shot triggers, so the engine "
                   "reverts them after they settle and re-arms the trigger): " +
                   "; ".join("%s %s -> %s" % (src, trig, ",".join(map(str, secs[:6])) + ("..." if len(secs) > 6 else ""))
                             for src, trig, secs in seals) + ".\n")
    if res["orphans"]:
        oa = [a for a in res["orphan_acts"] if a.changes]
        out.append("Triggers deathmatch cannot fire (thing tid -> things): %s; their sector actions: %d%s.\n" % (
            "; ".join("%d -> %s" % (t, "/".join(sorted(v))) for t, v in sorted(res["orphans"].items())),
            len(oa), " (opening areas: fired at level start by p_dmfix.c)" if
            res["noorph_reach"] != res["open_reach"] else ""))
    if res["stranded"]:
        out.append("Starts outside the part in play even fully open: sectors %s.\n" % ",".join(map(str, res["stranded"])))
    if res["open_trapped"]:
        out.append("Trapped even fully open (no way back to a start): sectors %s.\n" %
                   ",".join(map(str, res["open_trapped"][:20])))
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("wad")
    ap.add_argument("--maps", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--info", default=os.path.join(HERE, "..", "..", "doom64", "doominfo.c"))
    a = ap.parse_args(argv)
    info = load_info(a.info)
    w = Wad.load(a.wad, n64=True)
    want = [x.strip().upper() for x in a.maps.split(",") if x.strip()]
    results = []
    for l in w.lumps:
        if not re.match(r"MAP\d\d$", l.name) or (want and l.name not in want):
            continue
        m = N64Map.from_lump(l)
        results.append(analyse(l.name, m, info))

    hdr = ["# Deathmatch blocking triggers", "",
           "Generated by `python tools/dmfix/dmseal.py doom64/Data/DOOM64.WAD --out docs/DM_TRIGGERS.md`. Map numbers,",
           "line, sector and macro indices only; no game data.", "",
           "## How to read it", "",
           "The tool models every sector move a trigger can make (line specials and MACROS steps, macros run in order",
           "with their 204 integers) and floods the sector graph from the starts (64 units of headroom, 24-unit steps,",
           "any drop, teleporter lines; raise doors count as open, returning lifts as rideable).",
           "",
           "* **Sealing actions**: one-shot triggers that leave sectors more closed than at map start (door shut for",
           "  good, floor raised, ceiling lowered). Deathmatch with DM Trigger Fixes (doom64/p_dmfix.c): the sector moves",
           "  back to its most open resting state 5 s after it settles and the triggers acting on its tag are re-armed.",
           "* **SEAL rows**: sealing actions that measurably cut sectors off: *cut off* = drop out of the connected part",
           "  of the map holding the most starts (measured with every opening applied); *trapped* = reachable, no way back.",
           "* **OPEN-STRANDS rows**: actions that open something but strand sectors on the way (a floor that sinks). The",
           "  engine keeps the most open state, so these are not reverted. */repeatable* = moved by a repeatable trigger",
           "  (lift-like macro); the engine leaves those alone.",
           "* **Orphan triggers**: thing tids whose death/pickup trigger (MTF_ONDEATH/MTF_ONTOUCH) can never fire in",
           "  deathmatch because the thing is not spawned (monsters with the default Monsters setting, keys,",
           "  MTF_NODEATHMATCH). The engine fires them shortly after the level starts (not exits, teleports, freezes or",
           "  traps aimed at the activator). *without the triggers deathmatch cannot fire* shows how much of the map",
           "  depends on them.",
           "* **Trapped / stranded**: static layout (one-way drops, teleporters, start areas you cannot return to); no",
           "  trigger involved, not changed by the engine. Stranded starts are DM/player starts outside the main part.",
           "",
           "Notes on the rows the rule does not cover:",
           "",
           "* MAP21 macro 257 (use line 1404) turns a room into steps and sinks sectors 34, 35, 56 (tag 27) from -128",
           "  to -536: a pit with no way out. Per-map override in p_dmfix.c: those floors rise back after 5 s.",
           "* Macros that turn two-sided lines into walls (218 Modify Line Flags with an ML_BLOCKING template):",
           "  MAP08 macro 256 (tag 5), MAP22 macro 264 (tag 72), MAP29 macro 272 (tag 102), MAP32 macro 264 (tag 32).",
           "  p_dmfix.c clears ML_BLOCKING again 5 s after the macro is done with them.",
           "* MAP32 macro 256 (walk line 123) lowers sector 14 by 25 units by the crusher corridor; only one",
           "  25-unit step is affected (the model's 24-unit step limit). Left as is.",
           "",
           "Limits: a static model. It does not know about crushers stopped half way, monsters, damage floors or",
           "jumps, and approximates stairs and relative macro moves. Treat rows as leads, verified in play for the",
           "maps listed in p_dmfix.c's test table.", "",
           "## Summary", "", "| map | DM starts | sealing actions | SEAL rows | OPEN-STRANDS rows | orphan triggers | trapped when open | stranded starts |",
           "|---|---|---|---|---|---|---|---|"]
    for r in results:
        hdr.append("| %s | %d | %d | %d | %d | %d | %d | %d |" % (
            r["name"], r["dmstarts"], len(r["seals"]), sum(1 for x in r["rows"] if x[1] == "SEAL"),
            sum(1 for x in r["rows"] if x[1] == "OPEN-STRANDS"), len(r["orphans"]), len(r["open_trapped"]), len(r["stranded"])))
    hdr += ["", "## Per map", ""]
    text = "\n".join(hdr) + "\n" + "\n".join(describe(r) for r in results) + "\n"
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print("wrote", a.out)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main(sys.argv[1:])
