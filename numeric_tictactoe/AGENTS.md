# AGENTS.md — Numeric Tic-Tac-Toe

## Project
A Numeric Tic-Tac-Toe game in Python with a tkinter UI. All code lives in `game.py`.

## Rules
- Player 1 (Odd) places 1, 3, 5, 7, 9. Player 2 (Even) places 2, 4, 6, 8.
- Each number can be used only once.
- A player wins by completing a row, column or diagonal of three numbers that sum to **15**.
- If the board fills (or the next player has no numbers left) with no winning line, the game is a draw.

## Setup
```bash
cd numeric_tictactoe
python3 -m venv .venv          # tkinter ships with Python; it is not pip-installable
source .venv/bin/activate
python game.py
```

## Conventions
- Keep game logic (pure functions on a 3x3 `board` of `int | None`) separate from the tkinter class, so logic can be tested without a window.
- Don't use Windows-only tkinter colors such as `SystemButtonFace`; this is developed on macOS.

## Status
- [x] `NumericTicTacToe` class: window, 3x3 grid, number picker, New Game button.
- [x] Basic win/draw helpers: `is_winning_line`, `check_winner`, `is_board_full`, `is_draw`.
- [x] Bot: `move_suggestion(board, bot_numbers, opponent_numbers) -> (row, col, number) | None`.
  Scores every possible move: win now (+1000); for each line left with one empty cell,
  missing number held by opponent (-100), missing number held by bot (+10). Random tie-break.
  Wired into the UI: human = Odd, bot = Even (`BOT_SIDE`).
- [x] Mode toggle under the board: "Human vs Bot" / "Human vs Human". Sets `self.bot_player`
  (`BOT_SIDE` or `None`) and starts a new game; names come from `player_name()`.
- [x] Undo/Redo buttons: `history` / `redo_stack` of `(player, row, col, number)`. Undo clears
  the cell and gives the number back to its player; against the bot one Undo takes back the
  bot's reply and the human's move. A new move clears the redo stack.

## Next tasks
1. **Game win logic**: finish and harden the win/draw rules: validate moves (cell empty, number unused, number belongs to the current player), handle the early draw cleanly, and add unit tests for wins, draws and invalid moves.
2. **Bot vs person**: add a computer opponent so a human can play against the bot. Decide which side the human plays and how strong the bot is (random, rule-based such as "win, else block", or minimax). Keep the bot as a pure function `choose_move(board, available_numbers) -> (row, col, number)` so it can be tested apart from the UI.
