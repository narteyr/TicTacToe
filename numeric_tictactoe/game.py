"""Numeric Tic-Tac-Toe.

Rules (the standard version of the game):
- Player 1 (Odd) places the numbers 1, 3, 5, 7, 9.
- Player 2 (Even) places the numbers 2, 4, 6, 8.
- Each number can be used only once.
- The player who completes a full line (row, column or diagonal)
  whose three numbers add up to 15 wins.
- If the board fills with no such line, it's a draw.
"""

import random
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


# ---------- Bot ----------

def possible_moves(board, numbers):
    """Every (row, col, number) the player can play with their remaining numbers."""
    return [(r, c, n)
            for r in range(SIZE) for c in range(SIZE) if board[r][c] is None
            for n in numbers]


def open_line_needs(board):
    """For each line with exactly one empty cell, the number that would complete it to 15."""
    needs = []
    for line in LINES:
        values = [board[r][c] for r, c in line]
        if values.count(None) == 1:
            needs.append(TARGET_SUM - sum(v for v in values if v is not None))
    return needs


def score_move(board, move, bot_numbers, opponent_numbers):
    """Higher is better for the bot."""
    r, c, n = move
    board[r][c] = n                      # try the move...
    try:
        if check_winner(board):
            return 1000                  # wins right now
        bot_left = [x for x in bot_numbers if x != n]
        score = 0
        for need in open_line_needs(board):
            if need in opponent_numbers:
                score -= 100             # hands the opponent a win next turn
            elif need in bot_left:
                score += 10              # sets up a line only the bot can finish
        return score
    finally:
        board[r][c] = None               # ...then undo it


def move_suggestion(board, bot_numbers, opponent_numbers):
    """Pick the bot's move: (row, col, number), or None if it has no move.

    Looks at every move the bot can make with its remaining numbers and prefers:
      1. a move that completes a line to 15 (win),
      2. never leaving a line whose missing number is one the opponent still holds
         (this also blocks the opponent's existing threats),
      3. leaving lines whose missing number has the bot's parity, so only the bot
         can finish them.
    Ties are broken randomly.
    """
    moves = possible_moves(board, bot_numbers)
    if not moves:
        return None
    scored = [(score_move(board, m, bot_numbers, opponent_numbers), m) for m in moves]
    best = max(s for s, _ in scored)
    return random.choice([m for s, m in scored if s == best])


# ---------- Tkinter app ----------

class NumericTicTacToe:
    PLAYERS = {
        1: {"name": "Player 1 (Odd)", "numbers": [1, 3, 5, 7, 9]},
        2: {"name": "Player 2 (Even)", "numbers": [2, 4, 6, 8]},
    }
    BOT_SIDE = 2            # in Human vs Bot mode the bot plays Even
    BOT_DELAY_MS = 500

    def __init__(self, root):
        self.root = root
        self.root.title("Numeric Tic-Tac-Toe")

        # Game mode: "bot" = Human vs Bot, "human" = Human vs Human.
        self.mode = tk.StringVar(value="bot")
        self.bot_player = self.BOT_SIDE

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

        controls = tk.Frame(root)
        controls.grid(row=SIZE + 2, column=0, columnspan=SIZE, pady=(0, 8))
        self.undo_btn = tk.Button(controls, text="Undo", command=self.undo)
        self.undo_btn.pack(side=tk.LEFT, padx=4)
        tk.Button(controls, text="New Game", command=self.new_game).pack(side=tk.LEFT, padx=4)
        self.redo_btn = tk.Button(controls, text="Redo", command=self.redo)
        self.redo_btn.pack(side=tk.LEFT, padx=4)

        mode_frame = tk.Frame(root)
        mode_frame.grid(row=SIZE + 3, column=0, columnspan=SIZE, pady=(0, 10))
        for label, value in (("Human vs Bot", "bot"), ("Human vs Human", "human")):
            tk.Radiobutton(mode_frame, text=label, value=value, variable=self.mode,
                           indicatoron=False, width=14, command=self.on_mode_change
                           ).pack(side=tk.LEFT, padx=2)

        self.bot_job = None
        self.new_game()

    def new_game(self):
        """Reset all state and the UI for a fresh game."""
        self.cancel_bot_move()
        self.board = [[None] * SIZE for _ in range(SIZE)]
        self.available = {p: list(info["numbers"]) for p, info in self.PLAYERS.items()}
        self.history = []       # moves played, as (player, row, col, number)
        self.redo_stack = []    # moves undone, most recent last
        self.current_player = 1
        self.game_over = False
        for row in self.cells:
            for btn in row:
                btn.config(text="", state=tk.NORMAL, bg=self.default_bg)
        self.refresh_ui()

    def on_mode_change(self):
        """Switching between Human vs Bot and Human vs Human starts a new game."""
        self.bot_player = self.BOT_SIDE if self.mode.get() == "bot" else None
        self.new_game()

    def player_name(self, player):
        parity = "Odd" if player == 1 else "Even"
        if self.bot_player is None:
            return self.PLAYERS[player]["name"]
        return f"Bot ({parity})" if player == self.bot_player else f"You ({parity})"

    def on_cell_click(self, r, c):
        if self.game_over or self.current_player == self.bot_player:
            return
        self.play(r, c, self.selected_number.get())

    def schedule_bot_move(self):
        self.bot_job = self.root.after(self.BOT_DELAY_MS, self.bot_move)

    def cancel_bot_move(self):
        if self.bot_job is not None:
            self.root.after_cancel(self.bot_job)
            self.bot_job = None

    def bot_move(self):
        self.bot_job = None
        if self.game_over or self.current_player != self.bot_player:
            return
        move = move_suggestion(self.board, self.available[self.bot_player],
                               self.available[self.other_player()])
        if move:
            self.play(*move)

    def play(self, r, c, number):
        """Place a number for the current player, then check for win/draw and switch turns."""
        if self.board[r][c] is not None or number not in self.available[self.current_player]:
            return
        self.redo_stack.clear()          # a new move discards the undone moves
        self.place(r, c, number)
        if not self.finish_turn() and self.current_player == self.bot_player:
            self.schedule_bot_move()

    def place(self, r, c, number):
        """Put the current player's number on the board and record it in the history."""
        self.board[r][c] = number
        self.available[self.current_player].remove(number)
        self.cells[r][c].config(text=str(number))
        self.history.append((self.current_player, r, c, number))

    def finish_turn(self):
        """Check for win/draw after a move. Returns True if the game ended, else switches turns."""
        winning_line = check_winner(self.board)
        if winning_line:
            self.end_game(f"{self.player_name(self.current_player)} wins!", winning_line)
        elif is_board_full(self.board) or not self.available[self.other_player()]:
            self.end_game("It's a draw!")
        else:
            self.current_player = self.other_player()
            self.refresh_ui()
            return False
        return True

    def undo(self):
        """Take back the last move, giving its number back to the player who played it.

        Against the bot, keeps undoing until it is the human's turn again, so one
        click takes back the bot's reply and the human's move together.
        """
        self.cancel_bot_move()
        if not self.history:
            return
        self.game_over = False
        for row in self.cells:
            for btn in row:
                btn.config(bg=self.default_bg)
        while self.history:
            player, r, c, number = self.history.pop()
            self.board[r][c] = None
            self.available[player].append(number)
            self.available[player].sort()
            self.cells[r][c].config(text="")
            self.redo_stack.append((player, r, c, number))
            self.current_player = player
            if player != self.bot_player:
                break
        self.refresh_ui()

    def redo(self):
        """Replay moves that were undone, up to the human's next turn (or the end of the game)."""
        self.cancel_bot_move()
        if self.game_over or not self.redo_stack:
            return
        while self.redo_stack:
            _, r, c, number = self.redo_stack.pop()
            self.place(r, c, number)
            if self.finish_turn():
                return
            if self.current_player != self.bot_player:
                break
        if self.current_player == self.bot_player:
            self.schedule_bot_move()     # nothing left to redo: let the bot play live

    def other_player(self):
        return 2 if self.current_player == 1 else 1

    def refresh_ui(self):
        self.status.config(text=f"{self.player_name(self.current_player)}: pick a number, then a cell")
        for widget in self.picker.winfo_children():
            widget.destroy()
        numbers = self.available[self.current_player]
        if numbers:
            self.selected_number.set(numbers[0])
        for n in numbers:
            tk.Radiobutton(self.picker, text=str(n), value=n, variable=self.selected_number,
                           font=("Helvetica", 14), indicatoron=False, width=3).pack(side=tk.LEFT, padx=2)
        self.update_history_buttons()

    def update_history_buttons(self):
        self.undo_btn.config(state=tk.NORMAL if self.history else tk.DISABLED)
        self.redo_btn.config(state=tk.NORMAL if self.redo_stack and not self.game_over else tk.DISABLED)

    def end_game(self, message, winning_line=None):
        self.game_over = True
        self.status.config(text=message)
        for r, c in winning_line or []:
            self.cells[r][c].config(bg="light green")
        for widget in self.picker.winfo_children():
            widget.config(state=tk.DISABLED)
        self.update_history_buttons()
        messagebox.showinfo("Game over", message)


if __name__ == "__main__":
    root = tk.Tk()
    NumericTicTacToe(root)
    root.mainloop()
