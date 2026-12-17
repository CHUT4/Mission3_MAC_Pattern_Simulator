# Mini NPU Simulator (`npu_sim.py`)

## Project Overview

Mini NPU Simulator is a menu-driven Python CLI application that models the core workflow of a tiny Neural Processing Unit (NPU). It classifies 3×3 binary grids (`0`s and `1`s) into pattern classes (`X`, `+`, `-`, `|`, or `UNKNOWN`) using element-wise **MAC (Multiply–Accumulate)** operations implemented with nested loops and the Python standard library only.

The simulator supports interactive row-by-row user input with live validation, persistent JSON storage (`data.json`), fault-tolerant batch analysis (`result.json`), visual grid rendering (`■` / `□`), optional debug logging, and a full automated `unittest` suite.

---

## Key Features

- **Interactive 3×3 Grid Input (`parse_row`, `input_grid`)**: Validates each row individually for exact length (3 values) and binary domain (`0` or `1`), re-prompting only the invalid row.
- **Nested-Loop MAC Engine (`mac_score`, `classify`)**: Computes element-wise MAC scores against registered templates without `sum()` or NumPy, reporting `UNKNOWN` on top-score ties.
- **Visual Grid & Template Viewer (`draw_grid`, `mode_show_templates`)**: Renders user grids and all registered templates with `■` / `□` blocks (plus an automatic `#` / `.` fallback for non-UTF-8 terminals) alongside Standard (`0/1`) and Penalty (`-1/1`) weights.
- **Persistent JSON Storage & Batch Analysis (`load_patterns`, `save_json`)**: Appends user-entered grids to `data.json` (`indent=2`, `ensure_ascii=False`) and batch-analyzes all entries into `result.json`, flagging malformed grids as `INVALID` without stopping.
- **Graceful Error Handling & Optional Logging (`configure_logging`)**: Never crashes with an unhandled Traceback on invalid menu choices, missing/corrupted JSON files, EOF, or `KeyboardInterrupt`, and supports structured debug logging via environment variables.
- **Penalty Template Experiment (`PENALTY_TEMPLATES`)**: Includes `-1` weights for empty cells to analyze tie-breaking and score margin behavior.

---

## Technology Stack

| Component | Technology / Detail |
| --- | --- |
| Language | Python 3.10+ (tested on Python 3.13.7) |
| Core Modules | Python Standard Library only (`json`, `os`, `logging`) |
| Testing | Python Standard Library `unittest` (`unittest.mock`, `tempfile`) |
| Data Format | UTF-8 JSON (`data.json`, `result.json`) |
| External Dependencies | None (`0` third-party packages required) |

---

## Installation & How to Run

### Prerequisites

Ensure **Python 3.10 or later** is installed:

```bash
python --version
```

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/CHUT4/Mission3_MAC_Pattern_Simulator.git
   cd Mission3_MAC_Pattern_Simulator
   ```

2. No `pip install` step is needed because the project uses the Python standard library only.

### Running the Simulator

Start the interactive CLI program:

```bash
python npu_sim.py
```

#### Menu Options

| Choice | Mode | Behavior |
| :---: | --- | --- |
| `1` | User input (3×3) | Reads a 3×3 grid row by row, draws the pattern (`■`/`□`), computes MAC scores, classifies it, and optionally appends it to `data.json`. |
| `2` | Analyze `data.json` | Classifies every entry in `data.json` (recording invalid entries as `INVALID`), prints a summary, and saves output to `result.json`. |
| `3` | Show template list | Displays all registered templates (`X`, `+`, `-`, `\|`) visually alongside Standard (`0/1`) and Penalty (`-1/1`) rows. |
| `0` | Exit | Prints `Exiting the program.` and exits cleanly. |

---

## Environment Variables

No API keys or secrets are required. The program works out of the box with default values, and optionally reads the following environment variables for file paths and debug logging:

| Variable | Required | Default | Description |
| --- | :---: | --- | --- |
| `NPU_DATA_PATH` | No | `data.json` | Path to the input pattern JSON file read/updated by Modes 1 and 2. |
| `NPU_RESULT_PATH` | No | `result.json` | Path to the batch classification output JSON file written by Mode 2. |
| `NPU_LOG_LEVEL` | No | `OFF` | Debug logging level (`OFF`, `DEBUG`, `INFO`, `WARNING`, `ERROR`). Keep `OFF` for clean CLI output. |
| `NPU_LOG_FILE` | No | *(empty — stderr)* | Optional file path to write logs when `NPU_LOG_LEVEL` is enabled (e.g., `npu_debug.log`). |

### Example with Environment Variables

**Windows PowerShell:**

```powershell
$env:NPU_LOG_LEVEL = "DEBUG"
$env:NPU_LOG_FILE = "npu_debug.log"
python npu_sim.py
```

**macOS / Linux (Bash):**

```bash
NPU_DATA_PATH=./custom_data.json NPU_LOG_LEVEL=INFO python npu_sim.py
```

---

## Usage & API Examples

### How MAC Classification Works

For each template, the MAC score sums element-wise products across all 9 cells using nested `for` loops:

$$\text{score} = \sum_{i=0}^{2}\sum_{j=0}^{2} \text{input}[i][j] \times \text{template}[i][j]$$

| `X` | `+` | `-` | `\|` |
| :---: | :---: | :---: | :---: |
| `1 0 1`<br>`0 1 0`<br>`1 0 1` | `0 1 0`<br>`1 1 1`<br>`0 1 0` | `0 0 0`<br>`1 1 1`<br>`0 0 0` | `0 1 0`<br>`0 1 0`<br>`0 1 0` |

### CLI Sample Runs

#### Mode 1: User Input (with Invalid Row Recovery, Visual Draw & Save)

```text
=== Mini NPU Simulator ===

[Select Mode]
1. User input (3x3)
2. Analyze data.json
3. Show template list
0. Exit
Select: 1
Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)
Row 1: 1 0 1
Row 2: 0 1
  Invalid input: Enter exactly 3 numbers. Please try again.
Row 2: 0 1 0
Row 3: 1 0 1

[Pattern]
■ □ ■
□ ■ □
■ □ ■

[MAC score] X=5, +=1, -=1, |=1
[Result] X
Save to data.json? (y/n): y
Name to save (id): my_x
Saved to data.json. (7 total)
```

#### Mode 2: Analyze `data.json`

```text
Select: 2

[Analyze data.json] 8 arrays
p1: X (X=5, +=1, -=1, |=1)
p2: + (X=1, +=5, -=3, |=3)
p3: X (X=4, +=1, -=1, |=1)
p4: + (X=2, +=5, -=3, |=3)
p5: UNKNOWN (X=5, +=5, -=3, |=3)
p6: INVALID (Not a 3x3 array)
my_x: X (X=5, +=1, -=1, |=1)
my_plus: + (X=1, +=5, -=3, |=3)
Results saved to result.json.
```

#### Error Handling Cases

```text
Select: 2
data.json not found.

Select: 9
Please choose 0, 1, 2, or 3.

Select: 0
Exiting the program.
```

### Python Module / API Usage

You can also import `npu_sim` directly in Python scripts or tests:

```python
import npu_sim

grid = [
    [1, 0, 1],
    [0, 1, 0],
    [1, 0, 1],
]

label, scores = npu_sim.classify(grid)
print(label, scores)
# Output: X {'X': 5, '+': 1, '-': 1, '|': 1}

penalty_label, penalty_scores = npu_sim.classify(grid, npu_sim.PENALTY_TEMPLATES)
print(penalty_label, penalty_scores)
# Output: X {'X': 5, '+': -3, '-': -3, '|': -3}
```

---

## Testing & Constraints

### Running Automated Unit Tests

Run the built-in `unittest` suite (`test_npu_sim.py`):

```bash
python -m unittest -v
```

The test suite verifies:
- `parse_row()` and `validate_grid()` edge cases (wrong count, non-binary integers, booleans, wrong dimensions)
- All 5 Background table classification cases plus `PENALTY_TEMPLATES`
- JSON round-trip with `indent=2` and UTF-8 `ensure_ascii=False`
- End-to-end CLI flows (Modes 1, 2, 3, invalid choices, missing/corrupted JSON)
- Optional debug file logging (`NPU_LOG_LEVEL` and `NPU_LOG_FILE`)

### Constraints & Deliverables

- **Standard Library Only**: Strictly uses Python 3.10+ built-in modules (`json`, `os`, `logging`, `unittest`) with zero external dependencies.
- **Nested-Loop MAC**: `mac_score()` explicitly multiplies and accumulates via nested `for` loops without `sum()` or NumPy.
- **Deliverable Files**:
  - `npu_sim.py` — main simulator program
  - `test_npu_sim.py` — automated `unittest` suite
  - `data.json` — 6 starter patterns (`p1`–`p6`) + 2 user-saved patterns (`my_x`, `my_plus`)
  - `result.json` — batch output from Mode 2 covering all 8 patterns
  - `test case/` — terminal screenshots verifying Levels 1–4, bonus tasks, and unit tests

---

## Challenge / Bonus Tasks

1. **Draw the Array (`■` and `□`)**: `draw_grid(grid)` prints the visual pattern immediately after user input (falling back to `#`/`.` if Unicode blocks cannot be encoded).
2. **Additional Patterns (`-` and `|`) + Mode `3. Show template list`**: Added horizontal (`-`) and vertical (`|`) templates plus Mode `3` (`mode_show_templates()`) to inspect both Standard and Penalty templates.
3. **Penalty Templates Experiment (`0` → `-1`)**: Tested all 5 Background table cases using `PENALTY_TEMPLATES`:

| Input Case | Standard (`0/1`) | Penalty (`-1/1`) |
| --- | --- | --- |
| Complete `X` | `X` (`X=5, +=1, -=1, \|=1`) | `X` (`X=5, +=-3, -=-3, \|=-3`) |
| Complete `+` | `+` (`X=1, +=5, -=3, \|=3`) | `+` (`X=-3, +=5, -=1, \|=1`) |
| `X` missing bottom-right | `X` (`X=4, +=1, -=1, \|=1`) | `X` (`X=4, +=-2, -=-2, \|=-2`) |
| `+` extra bottom-right | `+` (`X=2, +=5, -=3, \|=3`) | `+` (`X=-2, +=4, -=0, \|=0`) |
| **All 9 cells are `1`** | **`UNKNOWN` (`X=5, +=5, -=3, \|=3`)** | **`UNKNOWN` (`X=1, +=1, -=-3, \|=-3`)** |

---

## FAQ

### 1. Why does `UNKNOWN` occur when all 9 cells are `1`?
Both the `X` and `+` templates contain **exactly five `1`s** and four `0`s. When an all-`1` 3×3 grid (`[[1,1,1],[1,1,1],[1,1,1]]`) is multiplied element-wise against every template, both `X` and `+` achieve an identical top MAC score of **5** (higher than `-` and `|`, which each score **3**). Because there is a tie for the highest score, the simulator reports `UNKNOWN`.

### 2. Can Penalty Templates (`0` → `-1`) tell an all-`1` grid apart?
No — an all-`1` array **still results in `UNKNOWN`** (`X=1`, `+=1`). Because both `X` and `+` have 5 active cells (`1`) and 4 inactive cells (`-1`), the MAC score for both is $5 \times 1 + 4 \times (-1) = 1$, so they remain tied. However, penalty templates **do** widen the separation margin on non-tie patterns (for example, Complete `X` vs. `+` widens from a difference of `4` to `8`, and pure `-` or `|` inputs can now score `3` vs. `1` against `+`).

### 3. Why do pure `-` and `|` inputs tie with `+` under standard `0/1` templates?
Because every `1` in `-` (middle row) and `|` (middle column) is a subset of `+`, a pure `-` or `|` input achieves a score of `3` on both `+` and `-` (or `|`), causing a tie under `0/1` weights. Using `PENALTY_TEMPLATES` (`-1` weights) resolves this because `+` receives `-2` penalty points on its two unused arms, leaving `-` (or `|`) as the sole winner (`3` vs. `1`).

### 4. Why are `sum()` and NumPy not used in `mac_score()`?
To keep the implementation strictly within the Python standard library and demonstrate how a hardware NPU performs 9 explicit multiply-accumulate operations sequentially via nested `for` loops.

### 5. How do I enable debug logging without changing the code?
Set `NPU_LOG_LEVEL=DEBUG` (and optionally `NPU_LOG_FILE=npu_debug.log`) in your shell before running `python npu_sim.py`. By default `NPU_LOG_LEVEL` is `OFF` so CLI output stays clean.
