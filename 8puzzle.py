import tkinter as tk
from queue import PriorityQueue
import time

# ---------------- GOAL STATE ---------------- #
GOAL_STATE = (
    (1, 2, 3),
    (4, 5, 6),
    (7, 8, 0)
)

# ---------------- DIFFICULTY STATES ---------------- #
INITIAL_STATES = {
    "Easy": (
        (1, 8, 3),
        (4, 5, 2),
        (7, 0, 6)
    ),
    "Medium": (
        (1, 8, 3),
        (5, 0, 4),
        (6, 7, 2)
    ),
    "Hard": (
        (0, 6, 3),
        (8, 2, 5),
        (7, 4, 1)
    )
}

MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


# ---------------- HEURISTIC ---------------- #
def manhattan_distance(state):
    distance = 0
    for i in range(3):
        for j in range(3):
            value = state[i][j]
            if value != 0:
                gx = (value - 1) // 3
                gy = (value - 1) % 3
                distance += abs(gx - i) + abs(gy - j)
    return distance


# ---------------- NEIGHBOR STATES ---------------- #
def get_neighbors(state):
    neighbors = []
    x, y = next((i, j) for i in range(3) for j in range(3) if state[i][j] == 0)

    for dx, dy in MOVES:
        nx, ny = x + dx, y + dy
        if 0 <= nx < 3 and 0 <= ny < 3:
            new_state = [list(row) for row in state]
            new_state[x][y], new_state[nx][ny] = new_state[nx][ny], new_state[x][y]
            neighbors.append(tuple(tuple(row) for row in new_state))

    return neighbors


# ---------------- A* SEARCH ---------------- #
def a_star(start):
    pq = PriorityQueue()
    pq.put((0, start))
    came_from = {}
    cost = {start: 0}
    nodes_expanded = 0

    while not pq.empty():
        _, current = pq.get()
        nodes_expanded += 1

        if current == GOAL_STATE:
            break

        for neighbor in get_neighbors(current):
            new_cost = cost[current] + 1
            if neighbor not in cost or new_cost < cost[neighbor]:
                cost[neighbor] = new_cost
                priority = new_cost + manhattan_distance(neighbor)
                pq.put((priority, neighbor))
                came_from[neighbor] = current

    # Reconstruct path
    path = []
    state = GOAL_STATE
    while state != start:
        path.append(state)
        state = came_from[state]
    path.append(start)
    path.reverse()

    return path, nodes_expanded


# ---------------- GUI CLASS ---------------- #
class PuzzleGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("8-Puzzle Problem | A* Search Algorithm")
        self.root.resizable(False, False)

        self.current_state = INITIAL_STATES["Easy"]

        # Title
        tk.Label(
            root,
            text="8-Puzzle Problem Using A* Search",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, columnspan=3, pady=10)

        # Puzzle Grid
        self.tiles = [[None]*3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                lbl = tk.Label(
                    root,
                    width=6,
                    height=3,
                    font=("Arial", 22, "bold"),
                    bg="#f0f0f0",
                    borderwidth=2,
                    relief="ridge"
                )
                lbl.grid(row=i+1, column=j, padx=5, pady=5)
                self.tiles[i][j] = lbl

        # Controls
        self.mode = tk.StringVar(value="Easy")

        control_frame = tk.Frame(root)
        control_frame.grid(row=4, column=0, columnspan=3, pady=10)

        for idx, level in enumerate(["Easy", "Medium", "Hard"]):
            tk.Radiobutton(
                control_frame,
                text=level,
                variable=self.mode,
                value=level,
                command=self.reset_board,
                font=("Arial", 10)
            ).grid(row=0, column=idx, padx=10)

        self.solve_btn = tk.Button(
            root,
            text="Solve Using A* Search",
            font=("Arial", 12),
            bg="#007acc",
            fg="white",
            command=self.solve
        )
        self.solve_btn.grid(row=5, column=0, columnspan=3, pady=8)

        # Info Labels
        self.info = tk.Label(root, text="Heuristic: Manhattan Distance", font=("Arial", 10))
        self.info.grid(row=6, column=0, columnspan=3)

        self.stats = tk.Label(root, text="Steps: 0 | Nodes Expanded: 0", font=("Arial", 10))
        self.stats.grid(row=7, column=0, columnspan=3, pady=(0, 10))

        self.update_board(self.current_state)

    def update_board(self, state):
        for i in range(3):
            for j in range(3):
                value = state[i][j]
                self.tiles[i][j]["text"] = "" if value == 0 else str(value)
                self.tiles[i][j]["bg"] = "#1844ab" if value != 0 else "#cce7ff"

    def reset_board(self):
        self.current_state = INITIAL_STATES[self.mode.get()]
        self.update_board(self.current_state)
        self.stats.config(text="Steps: 0 | Nodes Expanded: 0")

    def solve(self):
        path, nodes = a_star(self.current_state)
        self.stats.config(text=f"Steps: {len(path)-1} | Nodes Expanded: {nodes}")
        self.animate(path)

    def animate(self, path):
        for state in path:
            self.update_board(state)
            self.root.update()
            time.sleep(1.5)


# ---------------- RUN ---------------- #
root = tk.Tk()
app = PuzzleGUI(root)
root.mainloop()