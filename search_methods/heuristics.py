from collections import deque
from sokoban.moves import UP, DOWN, LEFT, RIGHT
from sokoban.map import Map

def manhattan_minimal(map_state: Map):
    """
    Returns the sum of the minimal Manhattan distances from each box to any target.
    """
    boxes = list(map_state.positions_of_boxes.keys())
    targets = map_state.targets
    total = 0
    for box in boxes:
        min_dist = min(abs(box[0] - t[0]) + abs(box[1] - t[1]) for t in targets)
        total += min_dist
    return total

def bfs(map_state: Map, box):
    """
    Breadth-first search to find the shortest path from a box to all targets.
    Returns a dictionary of distances to each target.
    """
    targets = set(map_state.targets)
    distances = {}
    queue = deque([(box, 0)])
    visited = set()
    visited.add(box)

    while queue and targets:
        current_box, distance = queue.popleft()

        if current_box in targets:
            distances[current_box] = distance
            targets.remove(current_box)
            if not targets:
                break

        for move in [UP, DOWN, LEFT, RIGHT]:
            new_box_position = (current_box[0] + (move == UP) - (move == DOWN),
                                current_box[1] + (move == RIGHT) - (move == LEFT))
            if (0 <= new_box_position[0] < map_state.length
            and 0 <= new_box_position[1] < map_state.width
            and new_box_position not in visited
            and map_state.map[new_box_position[0]][new_box_position[1]] != 1):
                visited.add(new_box_position)
                queue.append((new_box_position, distance + 1,))

    return distances

def calculate_cost_matrix(map_state: Map, bfs_cache=None):
    """
    Calculate the cost matrix for the Hungarian algorithm.
    Each entry (i, j) represents the distance from box i
    to target j.
    If a box cannot reach a target, the distance is set to infinity.
    """
    if bfs_cache is None:
        bfs_cache = {}
    cost_matrix = []
    targets = map_state.targets

    for box_name, box in map_state.boxes.items():
        box_pos = (box.x, box.y)
        cache_key = (box_name, box_pos)
        if cache_key in bfs_cache:
            distances = bfs_cache[cache_key]
        else:
            distances = bfs(map_state, box_pos)
            bfs_cache[cache_key] = distances
        row = []
        for target in targets:
            if target in distances:
                row.append(distances[target])
            else:
                row.append(float('inf'))
        cost_matrix.append(row)
    return cost_matrix, bfs_cache

def hungarian_algorithm(map_state: Map, bfs_cache=None):
    """
    Returns the minimal total assignment cost using the Hungarian algorithm
    for the cost matrix generated from the current map state.
    """
    cost_matrix, bfs_cache = calculate_cost_matrix(map_state, bfs_cache)
    num_boxes = len(cost_matrix)
    num_targets = len(cost_matrix[0]) if num_boxes > 0 else 0

    # Dual variables for boxes and targets
    box_potentials = [0] * (num_boxes + 1)
    target_potentials = [0] * (num_targets + 1)
    target_match = [0] * (num_targets + 1)
    path_to = [0] * (num_targets + 1)

    for box_idx in range(1, num_boxes + 1):
        target_match[0] = box_idx
        min_cost_to_target = [float('inf')] * (num_targets + 1)
        used_target = [False] * (num_targets + 1)
        current_target = 0
        while True:
            used_target[current_target] = True
            current_box = target_match[current_target]
            delta = float('inf')
            next_target = -1
            for target_idx in range(1, num_targets + 1):
                if not used_target[target_idx]:
                    cost = cost_matrix[current_box - 1][target_idx - 1] - box_potentials[current_box] - target_potentials[target_idx]
                    if cost < min_cost_to_target[target_idx]:
                        min_cost_to_target[target_idx] = cost
                        path_to[target_idx] = current_target
                    if min_cost_to_target[target_idx] < delta:
                        delta = min_cost_to_target[target_idx]
                        next_target = target_idx
            for target_idx in range(num_targets + 1):
                if used_target[target_idx]:
                    box_potentials[target_match[target_idx]] += delta
                    target_potentials[target_idx] -= delta
                else:
                    min_cost_to_target[target_idx] -= delta
            current_target = next_target
            if target_match[current_target] == 0:
                break
        # Augmenting path
        while True:
            prev_target = path_to[current_target]
            target_match[current_target] = target_match[prev_target]
            current_target = prev_target
            if current_target == 0:
                break

    # Calculate the minimal total cost
    minimal_total_assignment_cost = -target_potentials[0]
    return minimal_total_assignment_cost

def precompute_target_distances(map_obj: Map):
    """
    Precompute minimal pushes from each cell to targets, ignoring other boxes.
    Returns a 2D list of distances.
    """
    rows = map_obj.length
    cols = map_obj.width
    dist = [[float('inf')] * cols for _ in range(rows)]
    queue = deque()

    # Initialize all targets with distance 0
    for tx, ty in map_obj.targets:
        dist[tx][ty] = 0
        queue.append((tx, ty))

    directions = [ (-1, 0), (1, 0), (0, -1), (0, 1) ]
    while queue:
        x, y = queue.popleft()
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols:
                if map_obj.map[nx][ny] != 1:
                    if dist[nx][ny] > dist[x][y] + 1:
                        dist[nx][ny] = dist[x][y] + 1
                        queue.append((nx, ny))
    return dist

def precomputed_heuristic(map_state: Map, precomputed_distances):
    """
    Heuristic function that uses precomputed distances to targets.
    It calculates the total distance from all boxes to their nearest target.
    It also adds the distance from the player to the nearest box.
    If a box is out of bounds, it returns infinity.
    """
    total = 0
    boxes = list(map_state.positions_of_boxes.keys())
    for bx, by in boxes:
        if 0 <= bx < len(precomputed_distances) and 0 <= by < len(precomputed_distances[0]):
            total += precomputed_distances[bx][by]
        else:
            return float('inf')
    if not boxes:
        return total
    px, py = map_state.player.x, map_state.player.y
    min_player_dist = min(abs(px - bx) + abs(py - by) for bx, by in boxes)
    return total + min_player_dist
