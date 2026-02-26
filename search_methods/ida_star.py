import inspect
from sokoban.map import Map

def ida_star(current_map: Map, heuristic):
    """
    Iterative Deepening A* algorithm.
    This function implements the IDA* search algorithm to find a solution path
    for the Sokoban puzzle. It uses a heuristic function to guide the search.
    """
    start = current_map.copy()
    bfs_cache = {}
    bound = heuristic(start) if len(inspect.signature(heuristic).parameters) == 1 else heuristic(start, bfs_cache)
    path = [start]
    states_visited = [0]

    def get_state_key(map_state):
        """
        Generate a unique key for the map state based on the positions of boxes and player.
        """
        return (tuple(sorted(map_state.positions_of_boxes.keys())), (map_state.player.x, map_state.player.y))

    def search(path, g, bound, bfs_cache, visited):
        """
        Perform the search for the IDA* algorithm.
        This function recursively explores the search space and returns the minimum bound.
        """
        current_map = path[-1]
        state_key = get_state_key(current_map)
        if state_key in visited:
            return float('inf')
        visited.add(state_key)
        states_visited[0] += 1

        # Call heuristic with or without bfs_cache
        if len(inspect.signature(heuristic).parameters) == 1:
            h = heuristic(current_map)
        else:
            h = heuristic(current_map, bfs_cache)
        f = g + h

        if f > bound:
            return f

        if current_map.is_solved():
            return "FOUND"

        min_bound = float('inf')
        neighbors = current_map.get_neighbours()
        def player_to_nearest_box(map_state):
            """
            Calculate the Manhattan distance from the player to the nearest box.
            """
            px, py = map_state.player.x, map_state.player.y
            return min(abs(px - bx) + abs(py - by) for bx, by in map_state.positions_of_boxes)

        neighbors.sort(key=player_to_nearest_box)
        for neighbor in neighbors:
            path.append(neighbor)
            t = search(path, g + 1, bound, bfs_cache, visited)
            if t == "FOUND":
                return "FOUND"
            min_bound = min(min_bound, t)
            path.pop()
        return min_bound

    while True:
        t = search(path, 0, bound, bfs_cache, set())

        if t == "FOUND":
            return path, states_visited[0]
        if t == float('inf'):
            return None, states_visited[0]
        if t <= bound:
            return None, states_visited[0]
        bound = t
