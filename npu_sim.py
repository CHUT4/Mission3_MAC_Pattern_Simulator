"""Mini NPU Simulator — Classifying 3x3 Patterns (X, +) with MAC Operations."""

import json
import logging
import os

DATA_PATH = os.environ.get("NPU_DATA_PATH", "data.json")
RESULT_PATH = os.environ.get("NPU_RESULT_PATH", "result.json")


def configure_logging() -> logging.Logger:
    """Configure optional debug logging via NPU_LOG_LEVEL and NPU_LOG_FILE."""
    log = logging.getLogger("npu_sim")
    for existing_handler in list(log.handlers):
        existing_handler.close()
        log.removeHandler(existing_handler)

    level_name = os.environ.get("NPU_LOG_LEVEL", "OFF").strip().upper()
    if level_name in ("OFF", "NONE", ""):
        log.disabled = True
        log.addHandler(logging.NullHandler())
        log.propagate = False
        return log

    log.disabled = False
    level = getattr(logging, level_name, logging.WARNING)
    if not isinstance(level, int):
        level = logging.WARNING
    log.setLevel(level)

    log_file = os.environ.get("NPU_LOG_FILE", "").strip()
    new_handler: logging.Handler
    if log_file:
        new_handler = logging.FileHandler(log_file, encoding="utf-8")
    else:
        new_handler = logging.StreamHandler()

    new_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    log.addHandler(new_handler)
    log.propagate = False
    return log


logger = configure_logging()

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
    "-": [
        [0, 0, 0],
        [1, 1, 1],
        [0, 0, 0],
    ],
    "|": [
        [0, 1, 0],
        [0, 1, 0],
        [0, 1, 0],
    ],
}

PENALTY_TEMPLATES: dict[str, list[list[int]]] = {
    label: [[-1 if cell == 0 else cell for cell in row] for row in grid]
    for label, grid in TEMPLATES.items()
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
                logger.warning("Invalid row %d input: %s", row_idx, exc)
                print(f"  Invalid input: {exc}. Please try again.")
                continue
            grid.append(row)
            break

    return grid


def validate_grid(grid: object) -> list[list[int]]:
    """Validate that grid is a 3x3 list of 0s and 1s and return a typed copy."""
    if not isinstance(grid, list) or len(grid) != 3:
        raise ValueError("Not a 3x3 array")

    validated: list[list[int]] = []
    for row in grid:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("Not a 3x3 array")
        clean_row: list[int] = []
        for cell in row:
            if isinstance(cell, bool) or not isinstance(cell, int) or cell not in (0, 1):
                raise ValueError("Grid values must be 0 or 1")
            clean_row.append(cell)
        validated.append(clean_row)
    return validated


def mac_score(grid: list[list[int]], template: list[list[int]]) -> int:
    """Compute the MAC (Multiply-Accumulate) score using nested loops."""
    score = 0
    for i in range(3):
        for j in range(3):
            score += grid[i][j] * template[i][j]
    return score


def draw_grid(grid: list[list[int]]) -> None:
    """Display a 3x3 grid visually using ■ (1) and □ (0)."""
    for row in grid:
        line = " ".join("■" if cell == 1 else "□" for cell in row)
        try:
            print(line)
        except UnicodeEncodeError:
            print(" ".join("#" if cell == 1 else "." for cell in row))


def format_scores(scores: dict[str, int]) -> str:
    """Format a score dictionary into a compact display string."""
    return ", ".join(f"{label}={score}" for label, score in scores.items())


def classify(
    grid: object,
    templates: dict[str, list[list[int]]] | None = None,
) -> tuple[str, dict[str, int]]:
    """Classify a 3x3 grid against templates based on MAC scores."""
    valid_grid = validate_grid(grid)
    active_templates = TEMPLATES if templates is None else templates
    scores: dict[str, int] = {}
    for label, template in active_templates.items():
        scores[label] = mac_score(valid_grid, template)

    max_score = max(scores.values())
    best_labels = [label for label, s in scores.items() if s == max_score]
    result = best_labels[0] if len(best_labels) == 1 else "UNKNOWN"
    logger.debug("Classified grid -> %s (%s)", result, scores)
    return result, scores


def load_patterns(path: str) -> list[dict]:
    """Load the patterns list from a JSON file."""
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or "patterns" not in data or not isinstance(data["patterns"], list):
        raise ValueError("Invalid JSON format: missing 'patterns' list")

    return data["patterns"]


def save_json(path: str, data: dict) -> None:
    """Save a dictionary to a JSON file with indent=2 and ensure_ascii=False."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def mode_user_input() -> None:
    """Handle Mode 1: read a 3x3 grid, draw it, compute MAC scores, classify, and optionally save."""
    grid = input_grid()
    print("\n[Pattern]")
    draw_grid(grid)
    result, scores = classify(grid)
    print(f"\n[MAC score] {format_scores(scores)}")
    print(f"[Result] {result}")

    save_choice = input("Save to data.json? (y/n): ").strip().lower()
    if save_choice != "y":
        return

    while True:
        pattern_id = input("Name to save (id): ").strip()
        if pattern_id:
            break
        print("  Name cannot be empty. Please try again.")

    if os.path.exists(DATA_PATH):
        try:
            patterns = load_patterns(DATA_PATH)
        except (json.JSONDecodeError, ValueError, OSError) as exc:
            logger.error("Failed to read %s: %s", DATA_PATH, exc)
            print(f"Failed to read {DATA_PATH}: {exc}")
            return
    else:
        patterns = []

    patterns.append({"id": pattern_id, "grid": grid})
    try:
        save_json(DATA_PATH, {"patterns": patterns})
    except OSError as exc:
        logger.error("Failed to save %s: %s", DATA_PATH, exc)
        print(f"Failed to save {DATA_PATH}: {exc}")
        return

    logger.info("Saved pattern '%s' to %s (%d total)", pattern_id, DATA_PATH, len(patterns))
    print(f"Saved to {DATA_PATH}. ({len(patterns)} total)")


def mode_analyze() -> None:
    """Handle Mode 2: analyze arrays stored in data.json and save results to result.json."""
    try:
        patterns = load_patterns(DATA_PATH)
    except FileNotFoundError:
        logger.warning("%s not found.", DATA_PATH)
        print(f"{DATA_PATH} not found.")
        return
    except (json.JSONDecodeError, ValueError, OSError) as exc:
        logger.error("Failed to read %s: %s", DATA_PATH, exc)
        print(f"Failed to read {DATA_PATH}: {exc}")
        return

    print(f"\n[Analyze {DATA_PATH}] {len(patterns)} arrays")
    results: list[dict] = []

    for idx, item in enumerate(patterns, start=1):
        if not isinstance(item, dict):
            item_id = f"item_{idx}"
            err = "Invalid pattern entry"
            logger.warning("Skipping %s: %s", item_id, err)
            results.append({"id": item_id, "label": "INVALID", "error": err})
            print(f"{item_id}: INVALID ({err})")
            continue

        item_id = str(item.get("id", f"item_{idx}"))
        grid = item.get("grid")
        try:
            label, scores = classify(grid)
        except ValueError as exc:
            logger.warning("Pattern %s invalid: %s", item_id, exc)
            results.append({"id": item_id, "label": "INVALID", "error": str(exc)})
            print(f"{item_id}: INVALID ({exc})")
            continue

        results.append({"id": item_id, "label": label, "scores": scores})
        print(f"{item_id}: {label} ({format_scores(scores)})")

    try:
        save_json(RESULT_PATH, {"results": results})
    except OSError as exc:
        logger.error("Failed to save %s: %s", RESULT_PATH, exc)
        print(f"Failed to save {RESULT_PATH}: {exc}")
        return

    logger.info("Analyzed %d arrays -> %s", len(patterns), RESULT_PATH)
    print(f"Results saved to {RESULT_PATH}.")


def mode_show_templates() -> None:
    """Handle Mode 3: display all registered pattern templates."""
    print("\n[Template List]")
    print("Format: Visual  |  Standard (0/1)  |  Penalty (-1/1)")
    for label, grid in TEMPLATES.items():
        penalty = PENALTY_TEMPLATES[label]
        print(f"\nTemplate '{label}':")
        for std_row, pen_row in zip(grid, penalty):
            visual = " ".join("■" if cell == 1 else "□" for cell in std_row)
            try:
                print(f"  {visual}   |  {str(std_row):<13}  |  {pen_row}")
            except UnicodeEncodeError:
                fallback = " ".join("#" if cell == 1 else "." for cell in std_row)
                print(f"  {fallback}   |  {str(std_row):<13}  |  {pen_row}")


def main() -> None:
    """Run the Mini NPU Simulator menu loop."""
    print("=== Mini NPU Simulator ===")
    while True:
        print("\n[Select Mode]")
        print("1. User input (3x3)")
        print("2. Analyze data.json")
        print("3. Show template list")
        print("0. Exit")
        try:
            choice = input("Select: ").strip()
            if choice == "1":
                mode_user_input()
            elif choice == "2":
                mode_analyze()
            elif choice == "3":
                mode_show_templates()
            elif choice == "0":
                print("Exiting the program.")
                break
            else:
                print("Please choose 0, 1, 2, or 3.")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting the program.")
            break
        except Exception as exc:  # pragma: no cover - safety net against unexpected crashes
            logger.exception("Unexpected error in main loop")
            print(f"Unexpected error: {exc}")


if __name__ == "__main__":
    main()
