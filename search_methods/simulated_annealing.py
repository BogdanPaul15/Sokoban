import random
import numpy as np
from sokoban import Map

def simulated_annealing(current_map: Map, heuristic, t_init: float = 1_000_000, t_final: float = 0.1, alpha: float = 0.02, cooling: float = 0.9999, max_iters: int = 100000, seed: int = 666):
    """
    Simulated Annealing algorithm.
    This function implements the Simulated Annealing search algorithm to find a solution path
    for the Sokoban puzzle. It uses a heuristic function to guide the search.
    """
    np.random.seed(seed)
    random.seed(seed)

    def softmax(x: np.array) -> float:
        e_x = np.exp(x - np.max(x))
        return e_x / e_x.sum()

    state = current_map.copy()
    t = t_init
    iters, states = 0, 0
    path = [state.copy()]

    while t > t_final and iters < max_iters:
        iters += 1

        if state.is_solved():
            return path, states

        neigh_states = state.get_neighbours()
        if not neigh_states:
            break
        scores = [heuristic(neigh) for neigh in neigh_states]
        index = np.random.choice(len(neigh_states), p=softmax(-np.array(scores)))
        neighbour = neigh_states[index]
        states += 1

        if heuristic(neighbour) < heuristic(state):
            state = neighbour
            path.append(state.copy())
        else:
            delta = heuristic(state) - heuristic(neighbour)
            p = np.exp(delta / (t * alpha))
            if np.random.random() < p:
                state = neighbour
                path.append(state.copy())

        t = t * cooling

    if state.is_solved():
        return path, states

    return None, states
