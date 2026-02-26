import sys
import os
import time
from sokoban.map import Map
from sokoban.gif import save_images, create_gif
from search_methods.solver import Solver
from search_methods.heuristics import manhattan_minimal
from search_methods.heuristics import precomputed_heuristic
from search_methods.heuristics import hungarian_algorithm
from search_methods.simulated_annealing import simulated_annealing
from search_methods.ida_star import ida_star

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python main.py <algorithm> <input_file>")
        sys.exit(1)

    algorithm_arg = sys.argv[1].lower()
    input_path = sys.argv[2]

    if algorithm_arg == "ida*":
        algorithm = ida_star
    elif algorithm_arg == "simulated-annealing":
        algorithm = simulated_annealing
    else:
        print("Algorithm must be 'ida*' or 'simulated-annealing'")
        sys.exit(1)

    # Choose heuristic
    heuristic = hungarian_algorithm

    map_obj = Map.from_yaml(input_path)
    start_time = time.time()
    solver = Solver(map_obj)
    solution_path, nr_states = solver.solve(algorithm, heuristic)
    elapsed_time = time.time() - start_time
    if solution_path:
        print(f"Solved {input_path} in {len(solution_path)} moves.")
        print(f"Time elapsed: {elapsed_time:.2f} seconds.")
        # Save images and create GIF of the solution
        images_dir = "images/solution_steps"
        gif_dir = "images"
        gif_name = os.path.splitext(os.path.basename(input_path))[0] + "_solution.gif"
        save_images(solution_path, images_dir)
        create_gif(images_dir, gif_name, gif_dir)
    else:
        print(f"No solution found for {input_path}.")
