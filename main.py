"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads a batch from /input/<id>.in (the only file in /input) and writes one
answer per maze to /output/<id>.out. When no /input file exists (the public
sample check), reads stdin and writes stdout instead.

Each maze: 'S' start, 'E' exit, '.' open, '#' wall. Answer is the fewest
4-directional steps from S to E, or -1 if E is unreachable.

Speed design: the whole input is read as bytes once; each maze is laid out
once in a flat bytearray padded with a one-cell wall border (so neighbour
checks never need bounds tests); BFS runs over flat integer indices with a
plain list used as the queue (head pointer, no deque overhead). Distances
live in a single int list; a cell is a wall iff its grid byte is nonzero.
"""

import os
import sys

# '.' 'S' 'E' -> open (0); '#' stays 35, i.e. nonzero, i.e. a wall.
_TR = bytes.maketrans(b".SE", b"\x00\x00\x00")


def _solve_batch(data):
    """data: full input bytes. Returns the output bytes (one line per maze)."""
    lines = data.split(b"\n")
    pos = 0
    total = int(lines[pos])
    pos += 1
    out = []
    append_out = out.append
    for _ in range(total):
        r_c = lines[pos].split()
        pos += 1
        rows = int(r_c[0])
        cols = int(r_c[1])
        width = cols + 2
        size = (rows + 2) * width
        grid = bytearray(b"\x01") * size
        start = -1
        end = -1
        walls = 0
        base = width + 1
        for r in range(rows):
            row = lines[pos]
            pos += 1
            off = base + r * width
            grid[off:off + cols] = row.translate(_TR)
            walls += row.count(35)  # '#'
            j = row.find(83)  # 'S'
            if j >= 0:
                start = off + j
            k = row.find(69)  # 'E'
            if k >= 0:
                end = off + k
        # Open grids (few walls) favour searching from both ends at once:
        # each frontier covers about half the area. In corridor mazes the
        # two frontiers walk the same single path, so plain BFS is cheaper.
        if walls * 5 <= rows * cols * 2:
            append_out(b"%d" % _bidir(grid, width, start, end, size))
        else:
            append_out(b"%d" % _bfs(grid, width, start, end, size))
    return b"\n".join(out) + b"\n"


def _bidir(grid, width, start, end, size):
    """Bidirectional BFS. Each side expands one whole level at a time,
    always the side whose current depth is smaller; the best meeting found
    inside one level is the shortest path (any shorter path would meet
    inside that same level, at a node the other side has already reached).
    Returns -1 as soon as either side runs out of frontier."""
    d1 = [-1] * size
    d2 = [-1] * size
    d1[start] = 0
    d2[end] = 0
    q1 = [start]
    q2 = [end]
    h1 = 0
    h2 = 0
    depth1 = 0
    depth2 = 0
    while h1 < len(q1) and h2 < len(q2):
        if depth1 <= depth2:
            stop = len(q1)
            du = depth1 + 1
            best = -1
            while h1 < stop:
                u = q1[h1]
                h1 += 1
                v = u - 1
                if not grid[v] and d1[v] < 0:
                    if d2[v] >= 0:
                        tot = du + d2[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d1[v] = du
                        q1.append(v)
                v = u + 1
                if not grid[v] and d1[v] < 0:
                    if d2[v] >= 0:
                        tot = du + d2[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d1[v] = du
                        q1.append(v)
                v = u - width
                if not grid[v] and d1[v] < 0:
                    if d2[v] >= 0:
                        tot = du + d2[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d1[v] = du
                        q1.append(v)
                v = u + width
                if not grid[v] and d1[v] < 0:
                    if d2[v] >= 0:
                        tot = du + d2[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d1[v] = du
                        q1.append(v)
            depth1 += 1
            if best >= 0:
                return best
        else:
            stop = len(q2)
            du = depth2 + 1
            best = -1
            while h2 < stop:
                u = q2[h2]
                h2 += 1
                v = u - 1
                if not grid[v] and d2[v] < 0:
                    if d1[v] >= 0:
                        tot = du + d1[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d2[v] = du
                        q2.append(v)
                v = u + 1
                if not grid[v] and d2[v] < 0:
                    if d1[v] >= 0:
                        tot = du + d1[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d2[v] = du
                        q2.append(v)
                v = u - width
                if not grid[v] and d2[v] < 0:
                    if d1[v] >= 0:
                        tot = du + d1[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d2[v] = du
                        q2.append(v)
                v = u + width
                if not grid[v] and d2[v] < 0:
                    if d1[v] >= 0:
                        tot = du + d1[v]
                        if best < 0 or tot < best:
                            best = tot
                    else:
                        d2[v] = du
                        q2.append(v)
            depth2 += 1
            if best >= 0:
                return best
    return -1


def _bfs(grid, width, start, end, size):
    """Shortest 4-directional path length, or -1. Flat padded-grid BFS,
    level by level: visited cells are marked straight in the grid byte
    (wall and visited are both nonzero), so the hot loop needs one check
    per neighbour and no distance array at all."""
    grid[start] = 1
    queue = [start]
    head = 0
    qappend = queue.append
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
                qappend(v)
            v = u + 1
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                qappend(v)
            v = u - width
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                qappend(v)
            v = u + width
            if not grid[v]:
                if v == end:
                    return depth
                grid[v] = 1
                qappend(v)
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
