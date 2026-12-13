import os

TAB = bytes.maketrans(b".SE#\n", b"11100")

# Tier-2 corridor solver, compiled only when a maze turns out to be
# corridor-shaped (both probe frontiers stay <= 2 cells wide).
# Dijkstra over head cells (start / junctions / dead ends / target);
# degree-2 chains are walked in one go, counting steps.
CORRIDOR = """
def corridor(blk, w, si, ei):
    from _heapq import heappush, heappop
    g = b"\\0" * w + blk.translate(
        bytes.maketrans(b".SE#\\n", b"\\1\\1\\1\\0\\0")) + b"\\0" * w
    si += w
    ei += w
    n = len(g)
    dist = {si: 0}
    heap = [(0, si)]
    done = bytearray(n)
    heads = 0
    while heap:
        d, u = heappop(heap)
        if d != dist.get(u):
            continue
        if u == ei:
            return d
        heads += 1
        if heads > 1500:
            return None
        done[u] = 1
        for dd in (1, -1, w, -w):
            v = u + dd
            if not g[v] or done[v]:
                continue
            ss = w if dd == 1 or dd == -1 else 1
            cur = v
            steps = 1
            node = False
            while cur != ei and not done[cur]:
                if g[cur + dd]:
                    if g[cur + ss] or g[cur - ss]:
                        node = True
                        break
                    cur += dd
                elif g[cur + ss]:
                    if g[cur - ss]:
                        node = True
                        break
                    dd, ss = ss, -dd
                    cur += dd
                elif g[cur - ss]:
                    dd, ss = -ss, dd
                    cur += dd
                else:
                    break
                steps += 1
                if steps > n:
                    node = False
                    cur = -1
                    break
            else:
                node = True
            if cur == ei:
                node = True
            if node and cur >= 0:
                nd = d + steps
                if nd < dist.get(cur, 1 << 30):
                    dist[cur] = nd
                    heappush(heap, (nd, cur))
    return -1
"""

_corridor_fn = None


def solve(blk, rows, cols):
    # Make the stride odd so flat-index parity == checkerboard colour.
    # Even cols: the LF already acts as a wall pad column (stride cols+1).
    # Odd cols: insert one extra wall byte before each LF (stride cols+2).
    if cols & 1:
        blk = blk.replace(b"\n", b"#\n")
        w = cols + 2
    else:
        w = cols + 1
    si = blk.find(83)  # 'S'
    ei = blk.find(69)  # 'E'
    t = blk.translate(TAB)
    n = len(blk)
    # Half-width bitboards: one int per colour, bit h = cell 2h+colour,
    # built by reading the parity slice backwards as a binary number.
    masks = (int(t[n - 2 + (n & 1)::-2], 2),
             int(t[n - 1 - (n & 1)::-2], 2))
    k = (w - 1) // 2
    kp = k + 1
    # Neighbour offsets in half coordinates (stride w = 2k+1):
    #   even -> odd : h, h-1, h+k, h-k-1
    #   odd  -> even: h+1, h, h+k+1, h-k
    # Each side keeps unseen masks per colour; a layer is
    # expand(frontier) & unseen[other], then XOR it out of unseen
    # (cheaper than inverting a visited set every layer).
    # Side state: [frontier, unseen_even, unseen_odd, dist, colour,
    #              target_bit, target_colour]
    sides = []
    for a, b in ((si, ei), (ei, si)):
        bit = 1 << (a // 2)
        ue = masks[0] ^ bit if not a & 1 else masks[0]
        uo = masks[1] ^ bit if a & 1 else masks[1]
        sides.append([bit, ue, uo, 0, a & 1, 1 << (b // 2), b & 1])
    # Probe both ends a few layers, then commit to one direction.
    # This picks the narrow side of a pocket (fast -1) and detects
    # corridor mazes, without bidirectional meeting-parity hazards.
    wa = wb = pwa = pwb = wmax = 0
    for rnd in range(10):
        for s in sides:
            f, ue, uo, d, c, tb, tc = s
            if c:
                g = (f | f << 1 | f >> k | f << kp) & ue
                ue ^= g
            else:
                g = (f | f >> 1 | f << k | f >> kp) & uo
                uo ^= g
            if not g:
                return -1
            if c ^ 1 == tc and g & tb:
                return d + 1
            s[0], s[1], s[2], s[3], s[4] = g, ue, uo, d + 1, c ^ 1
        pwa, pwb = wa, wb
        wa = sides[0][0].bit_count()
        wb = sides[1][0].bit_count()
        wmax = max(wmax, wa, wb)
        if (min(wa, wb) >= 8 or (min(wa, wb) <= 2 and max(wa, wb) >= 8)
                or (rnd >= 5 and min(wa, wb) <= 2 and max(wa, wb) >= 4)):
            break
    if wmax <= 2 and rows * cols > 900:
        global _corridor_fn
        if _corridor_fn is None:
            ns = {}
            exec(CORRIDOR, ns)
            _corridor_fn = ns["corridor"]
        ans = _corridor_fn(blk, w, si, ei)
        if ans is not None:
            return ans
    # A shrinking frontier signals a contained component (pocket):
    # exhausting that side beats exploring the open side. Otherwise
    # commit to the narrower frontier.
    if wa < pwa and wb >= pwb:
        s = sides[0]
    elif wb < pwb and wa >= pwa:
        s = sides[1]
    else:
        s = sides[0] if wa <= wb else sides[1]
    f, ue, uo, d, c, tb, tc = s
    if tc != c:
        # One single step so the target colour lands on the second
        # half of every double step below (one target check per pair).
        if c:
            g = (f | f << 1 | f >> k | f << kp) & ue
            ue ^= g
        else:
            g = (f | f >> 1 | f << k | f >> kp) & uo
            uo ^= g
        if not g:
            return -1
        if g & tb:
            return d + 1
        f, d, c = g, d + 1, c ^ 1
    if c == 0:
        while True:
            g = (f | f >> 1 | f << k | f >> kp) & uo
            if not g:
                return -1
            uo ^= g
            h = (g | g << 1 | g >> k | g << kp) & ue
            if not h:
                return -1
            if h & tb:
                return d + 2
            ue ^= h
            f, d = h, d + 2
    else:
        while True:
            g = (f | f << 1 | f >> k | f << kp) & ue
            if not g:
                return -1
            ue ^= g
            h = (g | g >> 1 | g << k | g >> kp) & uo
            if not h:
                return -1
            if h & tb:
                return d + 2
            uo ^= h
            f, d = h, d + 2


def main():
    name = os.listdir("/input")[0]
    fd = os.open("/input/" + name, 0)
    data = os.read(fd, 1 << 21)
    while len(data) == 1 << 21:
        chunk = os.read(fd, 1 << 21)
        if not chunk:
            break
        data += chunk
    pos = data.find(b"\n")
    total = int(data[:pos])
    pos += 1
    answers = []
    for _ in range(total):
        end = data.find(b"\n", pos)
        sp = data.find(b" ", pos, end)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:end])
        pos = end + 1
        size = rows * (cols + 1)
        answers.append(str(solve(data[pos:pos + size], rows, cols)))
        pos += size
    out = ("\n".join(answers) + "\n").encode()
    path = "/output/" + name.rpartition(".")[0] + ".out"
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    except FileNotFoundError:
        os.mkdir("/output")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, out)
    os._exit(0)


main()
