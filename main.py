import os

# Translate a maze's bytes to a binary string: open cells ('.', 'S', 'E')
# become '1'; walls ('#') and the newline at each row's end become '0'.
# Keeping the newline as a wall bit gives a row stride of C + 1, so a
# step left from column 0 or right from column C - 1 lands on a wall bit
# and horizontal moves never wrap into the neighbouring row.
_TR = bytes.maketrans(b'#\n.SE', b'00111')
# For the cell-mode marks bytearray: visited-by-A = 1, by-B = 2, wall = 4.
_T01 = bytes.maketrans(b'01', b'\x00\x01')
_T02 = bytes.maketrans(b'01', b'\x00\x02')
_TWALL = bytes.maketrans(b'#\n.SE', b'\x01\x01\x00\x00\x00')


def _cell_bfs(grid, open_bits, free_a, free_b, fa, fb, da, db, w, n):
    # Continue the bidirectional search cell by cell. Used when both
    # frontiers have shrunk to a cell or two (long corridors): there a
    # bitboard layer costs the same as in an open grid but advances one
    # cell, while walking the corridor costs a few bytearray touches.
    # Marks are built in C: bin() of a visited bitboard, zero-padded to
    # the grid length, is exactly the grid in row order ('1' = visited),
    # so translating it gives per-cell marks; the three mark layers are
    # added bytewise as big integers (values stay under 8, no carries).
    va = open_bits ^ free_a
    vb = open_bits ^ free_b
    a_marks = bin(va)[2:].zfill(n).encode().translate(_T01)
    b_marks = bin(vb)[2:].zfill(n).encode().translate(_T02)
    walls = grid.translate(_TWALL)
    mk = bytearray(b'\x04' * w
                   + ((int.from_bytes(walls, 'big') << 2)
                      + int.from_bytes(a_marks, 'big')
                      + int.from_bytes(b_marks, 'big')).to_bytes(n, 'big')
                   + b'\x04' * w)

    def positions(f):
        out = []
        while f:
            lsb = f & -f
            out.append(n - lsb.bit_length() + w)
            f ^= lsb
        return out

    # Queues hold positions with -1 as the layer-boundary sentinel;
    # the wall padding rows keep every neighbour index in range.
    qa = positions(fa)
    qa.append(-1)
    qb = positions(fb)
    qb.append(-1)
    ha = 0
    hb = 0
    while True:
        # Expand A's frontier one layer. A neighbour marked by B is on
        # B's frontier (a B-visited cell next to a cell B has not
        # visited is at distance exactly db), so meeting it means the
        # answer is da + db + 1.
        while True:
            p = qa[ha]
            ha += 1
            if p < 0:
                break
            q = p - 1
            m = mk[q]
            if m == 0:
                mk[q] = 1
                qa.append(q)
            elif m & 2:
                return da + db + 1
            q = p + 1
            m = mk[q]
            if m == 0:
                mk[q] = 1
                qa.append(q)
            elif m & 2:
                return da + db + 1
            q = p - w
            m = mk[q]
            if m == 0:
                mk[q] = 1
                qa.append(q)
            elif m & 2:
                return da + db + 1
            q = p + w
            m = mk[q]
            if m == 0:
                mk[q] = 1
                qa.append(q)
            elif m & 2:
                return da + db + 1
        if ha >= len(qa):
            return -1
        qa.append(-1)
        da += 1
        while True:
            p = qb[hb]
            hb += 1
            if p < 0:
                break
            q = p - 1
            m = mk[q]
            if m == 0:
                mk[q] = 2
                qb.append(q)
            elif m & 1:
                return da + db + 1
            q = p + 1
            m = mk[q]
            if m == 0:
                mk[q] = 2
                qb.append(q)
            elif m & 1:
                return da + db + 1
            q = p - w
            m = mk[q]
            if m == 0:
                mk[q] = 2
                qb.append(q)
            elif m & 1:
                return da + db + 1
            q = p + w
            m = mk[q]
            if m == 0:
                mk[q] = 2
                qb.append(q)
            elif m & 1:
                return da + db + 1
        if hb >= len(qb):
            return -1
        qb.append(-1)
        db += 1


def _solve_one(grid, open_bits, s_bit, e_bit, w, n):
    # Bidirectional breadth-first search over big-integer bitboards:
    # each frontier is one int, and expanding a whole layer is four
    # shifts and a mask, all in C. The sides expand in turn, so their
    # depths differ by at most one and the first touch of the other
    # frontier gives the exact distance. If both frontiers stay tiny
    # for many layers (a corridor), hand over to the cell walk above.
    fa = s_bit
    fb = e_bit
    free_a = open_bits & ~s_bit
    free_b = open_bits & ~e_bit
    da = 0
    db = 0
    while True:
        na = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & free_a
        if na & fb:
            return da + db + 1
        if not na:
            return -1
        da += 1
        free_a ^= na
        fa = na
        nb = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & free_b
        if nb & fa:
            return da + db + 1
        if not nb:
            return -1
        db += 1
        free_b ^= nb
        fb = nb
        if (da >= 16 and not da & 7 and n > 2000
                and fa.bit_count() <= 2 and fb.bit_count() <= 2):
            return _cell_bfs(grid, open_bits, free_a, free_b,
                             fa, fb, da, db, w, n)


def solve(data):
    nl = data.find(b'\n')
    t = int(data[:nl])
    pos = nl + 1
    out = []
    append = out.append
    tr = _TR
    for _ in range(t):
        nl = data.find(b'\n', pos)
        sp = data.find(b' ', pos, nl)
        r = int(data[pos:sp])
        c = int(data[sp + 1:nl])
        w = c + 1
        n = r * w
        start = nl + 1
        grid = data[start:start + n]
        pos = start + n
        open_bits = int(grid.translate(tr), 2)
        # int(..., 2) puts the first byte at the most significant bit,
        # so byte p of the grid is bit n - 1 - p. Neighbour offsets are
        # the same set {+1, -1, +w, -w} either way round.
        s_bit = 1 << (n - 1 - grid.find(83))   # 'S'
        e_bit = 1 << (n - 1 - grid.find(69))   # 'E'
        append(str(_solve_one(grid, open_bits, s_bit, e_bit, w, n)))
    return ('\n'.join(out) + '\n').encode()


def main():
    cid = None
    path = None
    try:
        for nm in os.listdir('/input'):
            if nm.endswith('.in'):
                path = '/input/' + nm
                cid = nm[:-3]
                break
    except OSError:
        pass
    if path is None:
        # Local/sample mode: read stdin, print the answers.
        import sys
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.buffer.write(solve(data))
        return
    with open(path, 'rb') as f:
        data = f.read()
    outpath = '/output/' + cid + '.out'
    try:
        os.makedirs('/output', exist_ok=True)
        os.chmod('/output', 0o755)
    except OSError:
        pass
    with open(outpath, 'wb') as f:
        f.write(solve(data))
    try:
        # The grader reads outputs as another user: never leave them
        # readable only by owner/group, whatever the sandbox umask is.
        os.chmod(outpath, 0o644)
    except OSError:
        pass


if __name__ == '__main__':
    main()
