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


def mode_user_input() -> None:
    """Handle Mode 1: read a 3x3 grid from user input."""
    grid = input_grid()
    print("\n[Input Grid]")
    for row in grid:
        print(" ".join(str(cell) for cell in row))
    # TODO (Level 2): calculate MAC scores & classify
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
        except (EOFError, KeyboardInterrupt):
            print("\nExiting the program.")
            break

        if choice == "1":
            mode_user_input()
        elif choice == "2":
            mode_analyze()
        elif choice == "0":
            print("Exiting the program.")
            break
        else:
            print("Please choose 0, 1, or 2.")


if __name__ == "__main__":
    main()
