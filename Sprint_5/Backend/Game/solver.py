import time

from Game.board import CellState


class _OutOfBudget(Exception):
    pass


class Solver:
    """Plans moves for a smart automated game.

    It combines two ideas:
    1. Heuristic ordering: moves that leave fewer lonely pegs, and keep the pegs
       closer to the center, are tried first.
    2. Limited depth-first search: it backs up from dead ends and remembers
       boards it has already seen, until a one-peg ending is found or the
       time / node budget runs out. The best ending found is kept.
    """

    def __init__(self, game, time_limit=1.5, node_limit=300_000):
        board = game.board
        self.size = board.size
        self.time_limit = time_limit
        self.node_limit = node_limit
        playable = {(r, c) for r in range(self.size) for c in range(self.size)
                    if board.get_cell(r, c) != CellState.INVALID}
        self.bit = {cell: r_c for r_c, cell in enumerate(sorted(playable))}
        self.cells = {i: cell for cell, i in self.bit.items()}
        center = self.size // 2
        self.weight = {i: (r - center) ** 2 + (c - center) ** 2
                       for i, (r, c) in self.cells.items()}
        self.neighbors = {}
        for i, (r, c) in self.cells.items():
            mask = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and (r + dr, c + dc) in self.bit:
                        mask |= 1 << self.bit[(r + dr, c + dc)]
            self.neighbors[i] = mask
        self.jumps = []  # (from, over, to) bit numbers
        for (r, c), f in self.bit.items():
            for dr, dc in game.DIRECTIONS:
                over = (r + dr // 2, c + dc // 2)
                to = (r + dr, c + dc)
                if over in self.bit and to in self.bit:
                    self.jumps.append((f, self.bit[over], self.bit[to]))

    def _state(self, board):
        state = 0
        for cell, i in self.bit.items():
            if board.get_cell(*cell) == CellState.PEG:
                state |= 1 << i
        return state

    def _moves(self, state):
        return [(f, o, t) for f, o, t in self.jumps
                if (state >> f) & 1 and (state >> o) & 1 and not (state >> t) & 1]

    def _lonely(self, state):
        return sum(1 for i, mask in self.neighbors.items()
                   if (state >> i) & 1 and not state & mask)

    def _ordered(self, state, dist):
        """Legal moves, best first: (lonely pegs, distance from center) after the move."""
        scored = []
        for f, o, t in self._moves(state):
            child = state ^ (1 << f) ^ (1 << o) ^ (1 << t)
            child_dist = dist - self.weight[f] - self.weight[o] + self.weight[t]
            scored.append((self._lonely(child), child_dist, (f, o, t), child))
        scored.sort(key=lambda item: item[:2])
        return scored

    def _to_move(self, jump):
        f, _, t = jump
        (fr, fc), (tr, tc) = self.cells[f], self.cells[t]
        return (fr, fc, tr, tc)

    def plan(self, board):
        """Return a list of moves (from_row, from_col, to_row, to_col) from this board."""
        start = self._state(board)
        start_dist = sum(self.weight[i] for i in self.cells if (start >> i) & 1)
        deadline = time.monotonic() + self.time_limit
        seen = set()
        path = []
        best = {"pegs": None, "path": []}
        nodes = 0

        def search(state, dist):
            nonlocal nodes
            if state in seen:
                return False
            seen.add(state)
            nodes += 1
            children = self._ordered(state, dist)
            if not children:
                pegs = bin(state).count("1")
                if best["pegs"] is None or pegs < best["pegs"]:
                    best["pegs"], best["path"] = pegs, list(path)
                return pegs == 1
            # always finish the first dive, then respect the budget
            if best["pegs"] is not None and (
                    nodes >= self.node_limit or time.monotonic() > deadline):
                raise _OutOfBudget
            for _, child_dist, jump, child in children:
                path.append(jump)
                if search(child, child_dist):
                    return True
                path.pop()
            return False

        try:
            search(start, start_dist)
        except _OutOfBudget:
            pass
        return [self._to_move(jump) for jump in best["path"]]
