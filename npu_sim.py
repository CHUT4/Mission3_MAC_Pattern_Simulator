"""Mini NPU Simulator — Classifying 3x3 Patterns (X, +) with MAC Operations."""

TEMPLATES: dict[str, list[list[int]]] = {
    "X": [
        [1, 0, 1],
        [0, 1, 0],
        [1, 0, 1],
    ],
    "+": [
        [0, 1, 0],
        [1, 1, 1],
        [0, 1, 0],
    ],
}


def parse_row(text: str) -> list[int]:
    """Parse a space-separated row string into 3 integers (0 or 1)."""
    parts = text.strip().split()
    if len(parts) != 3:
        raise ValueError("Enter exactly 3 numbers")

    row: list[int] = []
    for part in parts:
        try:
            value = int(part)
        except ValueError as exc:
            raise ValueError("Enter only 0 or 1") from exc

        if value not in (0, 1):
            raise ValueError("Enter only 0 or 1")
        row.append(value)

    return row


def input_grid() -> list[list[int]]:
    """Prompt the user row by row for a 3x3 grid of 0s and 1s."""
    print("Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)")
    grid: list[list[int]] = []

    for row_idx in range(1, 4):
        while True:
            raw = input(f"Row {row_idx}: ")
            try:
                row = parse_row(raw)
            except ValueError as exc:
                print(f"  Invalid input: {exc}. Please try again.")
                continue
            grid.append(row)
            break

    return grid


def validate_grid(grid: object) -> None:
    """Validate that grid is a 3x3 list of 0s and 1s."""
    if not isinstance(grid, list) or len(grid) != 3:
        raise ValueError("Not a 3x3 array")

    for row in grid:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("Not a 3x3 array")
        for cell in row:
            if isinstance(cell, bool) or not isinstance(cell, int) or cell not in (0, 1):
                raise ValueError("Grid values must be 0 or 1")


def mac_score(grid: list[list[int]], template: list[list[int]]) -> int:
    """Compute the MAC (Multiply-Accumulate) score using nested loops."""
    score = 0
    for i in range(3):
        for j in range(3):
            score += grid[i][j] * template[i][j]
    return score


def classify(grid: list[list[int]]) -> tuple[str, dict[str, int]]:
    """Classify a 3x3 grid as 'X', '+', or 'UNKNOWN' based on MAC scores."""
    validate_grid(grid)
    scores: dict[str, int] = {}
    for label, template in TEMPLATES.items():
        scores[label] = mac_score(grid, template)

    max_score = max(scores.values())
    best_labels = [label for label, s in scores.items() if s == max_score]
    result = best_labels[0] if len(best_labels) == 1 else "UNKNOWN"
    return result, scores


def mode_user_input() -> None:
    """Handle Mode 1: read a 3x3 grid, compute MAC scores, and classify."""
    grid = input_grid()
    result, scores = classify(grid)
    print(f"\n[MAC score] X={scores['X']}, +={scores['+']}")
    print(f"[Result] {result}")
    # TODO (Level 3): save to data.json


def mode_analyze() -> None:
    """Handle Mode 2: analyze arrays stored in data.json."""
    print("Analyze data.json is not implemented yet (Level 3).")


def main() -> None:
    """Run the Mini NPU Simulator menu loop."""
    print("=== Mini NPU Simulator ===")
    while True:
        print("\n[Select Mode]")
        print("1. User input (3x3)")
        print("2. Analyze data.json")
        print("0. Exit")
        try:
            choice = input("Select: ").strip()
            if choice == "1":
                mode_user_input()
            elif choice == "2":
                mode_analyze()
            elif choice == "0":
                print("Exiting the program.")
                break
            else:
                print("Please choose 0, 1, or 2.")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting the program.")
            break


if __name__ == "__main__":
    main()
