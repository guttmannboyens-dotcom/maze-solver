"""64-Maze Blitz: minimum steps from S to E for every maze in <root>/input/*.in.

Each maze is one level-order breadth-first search over a flat byte grid. The
grid doubles as the visited table: a 1 is a cell still to visit, a 0 is a wall
or a cell already queued, so every neighbour costs one lookup and one branch.
"""
import os
import sys

# bytes.translate table: the three walkable bytes map to 1, everything else
# ('#' walls, '\r', stray padding) to 0.
WALK = bytearray(256)
for _byte in b".SE":
    WALK[_byte] = 1


def steps(grid, stride, start, end):
    """Fewest unit moves from start to end in the walkability grid, or -1.

    The grid is flat and wall-padded: cell (r, c) of the maze sits at
    (r + 1) * stride + c + 1, and the padding ring keeps every neighbour index
    inside the buffer, so no bounds test is needed. Cells are cleared as they
    are queued, so a cleared cell is either a wall or already reached.
    """
    if start == end:
        return 0
    visited = grid
    visited[start] = 0
    queue = [start]
    head = 0
    distance = 0
    while head < len(queue):
        # Everything already queued when the level starts is that level; the
        # cells appended while it is processed are the next one.
        level_end = len(queue)
        distance += 1
        while head < level_end:
            cell = queue[head]
            head += 1
            neighbour = cell - stride  # up
            if visited[neighbour]:
                if neighbour == end:
                    return distance
                visited[neighbour] = 0
                queue.append(neighbour)
            neighbour = cell + stride  # down
            if visited[neighbour]:
                if neighbour == end:
                    return distance
                visited[neighbour] = 0
                queue.append(neighbour)
            neighbour = cell - 1  # left
            if visited[neighbour]:
                if neighbour == end:
                    return distance
                visited[neighbour] = 0
                queue.append(neighbour)
            neighbour = cell + 1  # right
            if visited[neighbour]:
                if neighbour == end:
                    return distance
                visited[neighbour] = 0
                queue.append(neighbour)
    return -1


def solve(data):
    """One answer per maze in the batch of bytes `data`."""
    answers = []
    length = len(data)
    pos = 0
    while pos < length and data[pos] <= 32:
        pos += 1
    mazes = 0
    while data[pos] > 32:  # T, at most two digits in this competition
        mazes = mazes * 10 + data[pos] - 48
        pos += 1
    while mazes:
        mazes -= 1
        while data[pos] <= 32:
            pos += 1
        rows = data[pos] - 48  # 'R C' on one line: R then a space then C
        pos += 1
        while pos < length and data[pos] > 32:
            rows = rows * 10 + data[pos] - 48
            pos += 1
        while pos < length and data[pos] <= 32:
            pos += 1
        cols = 0
        while pos < length and data[pos] > 32:
            cols = cols * 10 + data[pos] - 48
            pos += 1
        while pos < length and data[pos] <= 32:
            pos += 1

        stride = cols + 2
        grid = bytearray(stride * (rows + 2))  # a '#' ring: all zeroes
        start = -1
        end = -1
        base = stride + 1
        for _ in range(rows):
            row = data[pos:pos + cols]
            grid[base:base + cols] = row.translate(WALK)
            found = row.find(b"S")
            if found >= 0:
                start = base + found
            found = row.find(b"E")
            if found >= 0:
                end = base + found
            pos += cols
            while pos < length and data[pos] <= 32:  # the row's own break(s)
                pos += 1
            base += stride
        answers.append(steps(grid, stride, start, end))
    return answers


def inputs(root):
    """The <root>/input/*.in files, as (path, output path) pairs."""
    folder = os.path.join(root, "input")
    try:
        names = sorted(name for name in os.listdir(folder) if name.endswith(".in"))
    except OSError:
        return []
    out_folder = os.path.join(root, "output")
    return [(os.path.join(folder, name), os.path.join(out_folder, name[:-3] + ".out"))
            for name in names]


def main():
    root = "/"
    if len(sys.argv) == 3 and sys.argv[1] == "--root":
        root = sys.argv[2]  # self-test: solve every <root>/input/*.in
    jobs = inputs(root)
    if not jobs:
        return
    out_folder = os.path.dirname(jobs[0][1])
    if not os.path.isdir(out_folder):
        try:
            os.makedirs(out_folder)
        except OSError:
            pass
    for path, out in jobs:
        with open(path, "rb") as handle:
            data = handle.read()
        answers = solve(data)
        text = "\n".join(map(str, answers))
        with open(out, "w", newline="\n") as handle:
            handle.write(text)
            if text:
                handle.write("\n")


if __name__ == "__main__":
    main()
