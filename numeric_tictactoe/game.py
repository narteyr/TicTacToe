"""Numeric Tic-Tac-Toe.

Rules (the standard version of the game):
- Player 1 (Odd) places the numbers 1, 3, 5, 7, 9.
- Player 2 (Even) places the numbers 2, 4, 6, 8.
- Each number can be used only once.
- The player who completes a full line (row, column or diagonal)
  whose three numbers add up to 15 wins.
- If the board fills with no such line, it's a draw.
"""

import tkinter as tk
from tkinter import messagebox

TARGET_SUM = 15
SIZE = 3

# Every row, column and diagonal as (row, col) positions.
LINES = (
    [[(r, c) for c in range(SIZE)] for r in range(SIZE)]
    + [[(r, c) for r in range(SIZE)] for c in range(SIZE)]
    + [[(i, i) for i in range(SIZE)]]
    + [[(i, SIZE - 1 - i) for i in range(SIZE)]]
)


# ---------- Game logic (no tkinter, so it is easy to test) ----------

def is_winning_line(board, line):
    """True if every cell in the line is filled and the numbers sum to 15."""
    values = [board[r][c] for r, c in line]
    return None not in values and sum(values) == TARGET_SUM


def check_winner(board):
    """Return the winning line (list of positions), or None if no one has won."""
    for line in LINES:
        if is_winning_line(board, line):
            return line
    return None


def is_board_full(board):
    return all(cell is not None for row in board for cell in row)


def is_draw(board):
    return is_board_full(board) and check_winner(board) is None


# ---------- Tkinter app ----------

class NumericTicTacToe:
    PLAYERS = {
        1: {"name": "Player 1 (Odd)", "numbers": [1, 3, 5, 7, 9]},
        2: {"name": "Player 2 (Even)", "numbers": [2, 4, 6, 8]},
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Numeric Tic-Tac-Toe")

        self.status = tk.Label(root, font=("Helvetica", 14))
        self.status.grid(row=0, column=0, columnspan=SIZE, pady=8)

        self.cells = [[None] * SIZE for _ in range(SIZE)]
        for r in range(SIZE):
            for c in range(SIZE):
                btn = tk.Button(root, width=4, height=2, font=("Helvetica", 28),
                                command=lambda r=r, c=c: self.on_cell_click(r, c))
                btn.grid(row=r + 1, column=c, padx=2, pady=2)
                self.cells[r][c] = btn
        self.default_bg = self.cells[0][0].cget("bg")

        # Picker for which number the current player will place.
        self.selected_number = tk.IntVar()
        self.picker = tk.Frame(root)
        self.picker.grid(row=SIZE + 1, column=0, columnspan=SIZE, pady=8)

        tk.Button(root, text="New Game", command=self.new_game).grid(
            row=SIZE + 2, column=0, columnspan=SIZE, pady=(0, 8))

        self.new_game()

    def new_game(self):
        """Reset all state and the UI for a fresh game."""
        self.board = [[None] * SIZE for _ in range(SIZE)]
        self.available = {p: list(info["numbers"]) for p, info in self.PLAYERS.items()}
        self.current_player = 1
        self.game_over = False
        for row in self.cells:
            for btn in row:
                btn.config(text="", state=tk.NORMAL, bg=self.default_bg)
        self.refresh_ui()

    def on_cell_click(self, r, c):
        if self.game_over or self.board[r][c] is not None:
            return
        number = self.selected_number.get()
        if number not in self.available[self.current_player]:
            return

        self.board[r][c] = number
        self.available[self.current_player].remove(number)
        self.cells[r][c].config(text=str(number))

        winning_line = check_winner(self.board)
        if winning_line:
            self.end_game(f"{self.PLAYERS[self.current_player]['name']} wins!", winning_line)
        elif is_board_full(self.board) or not self.available[self.other_player()]:
            self.end_game("It's a draw!")
        else:
            self.current_player = self.other_player()
            self.refresh_ui()

    def other_player(self):
        return 2 if self.current_player == 1 else 1

    def refresh_ui(self):
        self.status.config(text=f"{self.PLAYERS[self.current_player]['name']}: pick a number, then a cell")
        for widget in self.picker.winfo_children():
            widget.destroy()
        numbers = self.available[self.current_player]
        if numbers:
            self.selected_number.set(numbers[0])
        for n in numbers:
            tk.Radiobutton(self.picker, text=str(n), value=n, variable=self.selected_number,
                           font=("Helvetica", 14), indicatoron=False, width=3).pack(side=tk.LEFT, padx=2)

    def end_game(self, message, winning_line=None):
        self.game_over = True
        self.status.config(text=message)
        for r, c in winning_line or []:
            self.cells[r][c].config(bg="light green")
        for widget in self.picker.winfo_children():
            widget.config(state=tk.DISABLED)
        messagebox.showinfo("Game over", message)


if __name__ == "__main__":
    root = tk.Tk()
    NumericTicTacToe(root)
    root.mainloop()
