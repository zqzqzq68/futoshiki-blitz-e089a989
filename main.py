import os
import sys

_STRUCT = {}


def structures(n):
    got = _STRUCT.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + cc for cc in range(n) if cc != c]
            ps += [rr * n + c for rr in range(n) if rr != r]
            peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    rows = [i // n for i in range(n * n)]
    cols = [n + i % n for i in range(n * n)]
    got = (peers, units, rows, cols)
    _STRUCT[n] = got
    return got


def solve_puzzle(n, givens, pairs):
    peers, units, rows, cols = structures(n)
    m = n * n
    full = (1 << n) - 1
    lt = [[] for _ in range(m)]
    gt = [[] for _ in range(m)]
    for a, b in pairs:
        lt[a].append(b)
        gt[b].append(a)
    degree = [len(lt[i]) + len(gt[i]) for i in range(m)]

    def propagate(dom, stack, dirty):
        inq = bytearray(m)
        for cell in stack:
            inq[cell] = 1
        while True:
            while stack:
                cell = stack.pop()
                inq[cell] = 0
                mask = dom[cell]
                if mask == 0:
                    return False
                if mask & (mask - 1) == 0:
                    for p in peers[cell]:
                        pm = dom[p]
                        if pm & mask:
                            pm &= ~mask
                            if pm == 0:
                                return False
                            dom[p] = pm
                            dirty[rows[p]] = 1
                            dirty[cols[p]] = 1
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                if lt[cell]:
                    lo = (mask & -mask).bit_length()
                    cut = (1 << lo) - 1
                    for nb in lt[cell]:
                        nm = dom[nb]
                        if nm & cut:
                            nm &= ~cut
                            if nm == 0:
                                return False
                            dom[nb] = nm
                            dirty[rows[nb]] = 1
                            dirty[cols[nb]] = 1
                            if not inq[nb]:
                                inq[nb] = 1
                                stack.append(nb)
                if gt[cell]:
                    hi = mask.bit_length()
                    keep = (1 << (hi - 1)) - 1
                    for nb in gt[cell]:
                        nm = dom[nb]
                        if nm & ~keep:
                            nm &= keep
                            if nm == 0:
                                return False
                            dom[nb] = nm
                            dirty[rows[nb]] = 1
                            dirty[cols[nb]] = 1
                            if not inq[nb]:
                                inq[nb] = 1
                                stack.append(nb)
            pending = False
            for ui in range(2 * n):
                if not dirty[ui]:
                    continue
                dirty[ui] = 0
                once = 0
                twice = 0
                sing = 0
                unit = units[ui]
                for cell in unit:
                    cm = dom[cell]
                    twice |= once & cm
                    once |= cm
                    if cm & (cm - 1) == 0:
                        sing |= cm
                if once != full:
                    return False
                hidden = once & ~twice & ~sing
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for cell in unit:
                        if dom[cell] & bit:
                            dom[cell] = bit
                            dirty[rows[cell]] = 1
                            dirty[cols[cell]] = 1
                            if not inq[cell]:
                                inq[cell] = 1
                                stack.append(cell)
                            pending = True
                            break
            if not stack and not pending:
                return True

    def search(dom):
        best = -1
        best_cnt = 99
        best_deg = -1
        for i in range(m):
            cnt = dom[i].bit_count()
            if cnt > 1 and (cnt < best_cnt or (cnt == best_cnt and degree[i] > best_deg)):
                best = i
                best_cnt = cnt
                best_deg = degree[i]
        if best < 0:
            return dom
        mask = dom[best]
        bits = []
        while mask:
            bit = mask & -mask
            bits.append(bit)
            mask ^= bit
        if len(gt[best]) > len(lt[best]):
            bits.reverse()
        for bit in bits:
            nxt = dom[:]
            nxt[best] = bit
            dirty = bytearray(2 * n)
            dirty[rows[best]] = 1
            dirty[cols[best]] = 1
            if propagate(nxt, [best], dirty):
                got = search(nxt)
                if got is not None:
                    return got
        return None

    dom = [full] * m
    seed = []
    seeded = bytearray(m)
    for i in range(m):
        v = givens[i]
        if v:
            dom[i] = 1 << (v - 1)
            seed.append(i)
            seeded[i] = 1
    for a, b in pairs:
        if not seeded[a]:
            seeded[a] = 1
            seed.append(a)
        if not seeded[b]:
            seeded[b] = 1
            seed.append(b)
    dirty = bytearray(b"\x01") * (2 * n)
    if not propagate(dom, seed, dirty):
        return None
    return search(dom)


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    digits = "12345678"
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        pairs = []
        for _ in range(k):
            r1 = nums[pos]
            c1 = nums[pos + 1]
            r2 = nums[pos + 2]
            c2 = nums[pos + 3]
            pos += 4
            pairs.append((r1 * n + c1, r2 * n + c2))
        dom = solve_puzzle(n, givens, pairs)
        for r in range(n):
            base = r * n
            out.append(" ".join(digits[dom[base + c].bit_length() - 1] for c in range(n)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    ins = [name for name in names if name.endswith(".in")]
    if ins:
        name = sorted(ins)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        out_path = os.path.join(out_dir, name[:-3] + ".out")
    else:
        data = sys.stdin.buffer.read()
    result = solve_batch(data)
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
