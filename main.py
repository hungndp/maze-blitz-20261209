"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads a batch from /input/<id>.in (the only file in /input) and writes one
answer per maze to /output/<id>.out. When no /input file exists (the public
sample check), reads stdin and writes stdout instead.

Each maze: 'S' start, 'E' exit, '.' open, '#' wall. Answer is the fewest
4-directional steps from S to E, or -1 if E is unreachable.

Speed design (v-next): rows are joined once (C-side) and S/E/wall-count come
from single C scans of the joined bytes. Open grids (walls <= 40%) use
bidirectional BFS over Python big-int bitsets: one bit per cell (stride
C+1, the extra column is wall, so shifts never wrap), a whole frontier
expands with four shifts/ors/ands in C, always expanding the smaller
frontier. Two bail-out guards (frontier stays tiny, or expansions exceed
twice the Manhattan diameter) hand pathological long-path mazes to a
cell-level bidirectional BFS so the bitset can never be the slow path.
Corridor mazes (walls > 40%) use level-by-level plain BFS (list-as-queue)
on a padded flat bytearray, marking visited cells in the grid byte itself.
"""

import os
import sys

# '.' 'S' 'E' -> open (0); '#' stays 35, i.e. nonzero, i.e. a wall.
_TR = bytes.maketrans(b".SE", b"\x00\x00\x00")
# '#' -> '0', everything else -> '1', for int(..., 2) bitset building.
_TRB = bytes(48 if i == 35 else 49 for i in range(256))


def _solve_batch(data):
    """data: full input bytes. Returns the output bytes (one line per maze)."""
    lines = data.split(b"\n")
    pos = 0
    total = int(lines[pos])
    pos += 1
    out = []
    append_out = out.append
    for _ in range(total):
        head = lines[pos].split()
        pos += 1
        rows = int(head[0])
        cols = int(head[1])
        maze_rows = lines[pos:pos + rows]
        pos += rows
        joined = b"".join(maze_rows)
        start = joined.find(83)  # 'S'
        end = joined.find(69)  # 'E'
        # Open grids favour searching from both ends at once. In corridor
        # mazes the two frontiers walk the same single path, so plain BFS
        # over cells is cheaper than bitset levels.
        if rows <= 2 or cols <= 2:
            ans = _bfs(maze_rows, rows, cols, start, end)
        elif joined.count(35) * 5 <= rows * cols * 2:  # walls <= 40%
            ans = _bit_bidir(maze_rows, rows, cols, start, end)
            if ans is None:  # bail-out guard tripped: cell-level bidir
                ans = _cell_bidir(maze_rows, rows, cols, start, end)
        else:
            ans = _bfs(maze_rows, rows, cols, start, end)
        append_out(b"%d" % ans)
    return b"\n".join(out) + b"\n"


def _bit_bidir(maze_rows, rows, cols, start, end):
    """Bidirectional BFS on big-int bitsets. Bit i of a mask is cell i in
    row-major order with stride cols+1; the pad column is wall in the open
    mask, so <<1 / >>1 can never wrap into the next row. Expanding the
    smaller frontier is exact: before an expansion no meeting has been
    seen, so the shortest path exceeds da+db; a meeting inside the new
    level therefore has length exactly da+1+db. Returns None if a
    bail-out guard trips (caller falls back to cell BFS)."""
    width = cols + 1
    open_mask = int((b"#".join(maze_rows) + b"#")[::-1].translate(_TRB), 2)
    sr, sc = divmod(start, cols)
    er, ec = divmod(end, cols)
    fa = 1 << (sr * width + sc)
    fb = 1 << (er * width + ec)
    avail_a = open_mask & ~fa
    avail_b = open_mask & ~fb
    da = 0
    db = 0
    cap = 2 * (rows + cols) + 64
    while fa and fb:
        na = fa.bit_count()
        nb = fb.bit_count()
        if da + db > cap or (da + db >= 64 and na <= 4 and nb <= 4):
            return None
        if na <= nb:
            nf = ((fa << 1) | (fa >> 1) | (fa << width) | (fa >> width)) & avail_a
            if nf & fb:
                return da + 1 + db
            fa = nf
            avail_a ^= nf
            da += 1
        else:
            nf = ((fb << 1) | (fb >> 1) | (fb << width) | (fb >> width)) & avail_b
            if nf & fa:
                return db + 1 + da
            fb = nf
            avail_b ^= nf
            db += 1
    return -1


def _padded_grid(maze_rows, rows, cols, start, end):
    """Flat bytearray with a one-cell wall border; returns grid, width,
    padded start/end indices. A cell is a wall iff its byte is nonzero."""
    width = cols + 2
    grid = bytearray(b"\x01") * ((rows + 2) * width)
    base = width + 1
    for r, row in enumerate(maze_rows):
        off = base + r * width
        grid[off:off + cols] = row.translate(_TR)
    sr, sc = divmod(start, cols)
    er, ec = divmod(end, cols)
    return grid, width, (sr + 1) * width + sc + 1, (er + 1) * width + ec + 1


def _cell_bidir(maze_rows, rows, cols, start, end):
    """Cell-level bidirectional BFS (bitset bail-out fallback). Visited
    cells are marked in the grid byte itself (2 = side A, 3 = side B;
    walls are 1/35, open is 0), so there is no distance array: a meeting
    inside a level has length exactly da+1+db by the same argument as
    _bit_bidir. Lists as queues, smaller frontier expands first."""
    grid, width, start, end = _padded_grid(maze_rows, rows, cols, start, end)
    grid[start] = 2
    grid[end] = 3
    qa = [start]
    qb = [end]
    ha = 0
    hb = 0
    da = 0
    db = 0
    append_a = qa.append
    append_b = qb.append
    while ha < len(qa) and hb < len(qb):
        if len(qa) - ha <= len(qb) - hb:
            stop = len(qa)
            while ha < stop:
                u = qa[ha]
                ha += 1
                v = u - 1
                gv = grid[v]
                if gv == 0:
                    grid[v] = 2
                    append_a(v)
                elif gv == 3:
                    return da + 1 + db
                v = u + 1
                gv = grid[v]
                if gv == 0:
                    grid[v] = 2
                    append_a(v)
                elif gv == 3:
                    return da + 1 + db
                v = u - width
                gv = grid[v]
                if gv == 0:
                    grid[v] = 2
                    append_a(v)
                elif gv == 3:
                    return da + 1 + db
                v = u + width
                gv = grid[v]
                if gv == 0:
                    grid[v] = 2
                    append_a(v)
                elif gv == 3:
                    return da + 1 + db
            da += 1
        else:
            stop = len(qb)
            while hb < stop:
                u = qb[hb]
                hb += 1
                v = u - 1
                gv = grid[v]
                if gv == 0:
                    grid[v] = 3
                    append_b(v)
                elif gv == 2:
                    return da + 1 + db
                v = u + 1
                gv = grid[v]
                if gv == 0:
                    grid[v] = 3
                    append_b(v)
                elif gv == 2:
                    return da + 1 + db
                v = u - width
                gv = grid[v]
                if gv == 0:
                    grid[v] = 3
                    append_b(v)
                elif gv == 2:
                    return da + 1 + db
                v = u + width
                gv = grid[v]
                if gv == 0:
                    grid[v] = 3
                    append_b(v)
                elif gv == 2:
                    return da + 1 + db
            db += 1
    return -1


def _bfs(maze_rows, rows, cols, start, end):
    """Shortest 4-directional path length, or -1. Level-by-level BFS,
    list as queue with a head pointer; visited cells are marked straight in the grid byte
    (wall and visited are both nonzero), so the hot loop needs one check
    per neighbour and no distance array at all."""
    grid, width, start, end = _padded_grid(maze_rows, rows, cols, start, end)
    grid[start] = 1
    queue = [start]
    head = 0
    append = queue.append
    depth = 0
    while head < len(queue):
        stop = len(queue)
        depth += 1
        while head < stop:
            u = queue[head]
            head += 1
            v = u - 1
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                append(v)
            v = u + 1
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                append(v)
            v = u - width
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                append(v)
            v = u + width
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                append(v)
    return -1


def main():
    in_path = None
    in_name = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = "/input/" + name
            in_name = name[:-3]
            break
    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
        result = _solve_batch(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + in_name + ".out", "wb") as fh:
            fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        if not data:
            return
        sys.stdout.buffer.write(_solve_batch(data))


if __name__ == "__main__":
    main()
