from sokoban.map import Map

class Solver:
    """Solver for Sokoban puzzles."""

    def __init__(self, map_obj: Map) -> None:
        self.map = map_obj

    def solve(self, algorithm, heuristic):
        """
        Solve the Sokoban puzzle using the specified algorithm and heuristic.
        """
        return algorithm(self.map, heuristic)
