"""Unit tests for Mini NPU Simulator (npu_sim.py) using Python standard library."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import npu_sim


class TestParseRow(unittest.TestCase):
    """Tests for Level 1 row parsing and validation."""

    def test_valid_rows(self) -> None:
        self.assertEqual(npu_sim.parse_row("1 0 1"), [1, 0, 1])
        self.assertEqual(npu_sim.parse_row("  0   1  0  "), [0, 1, 0])

    def test_wrong_value_count(self) -> None:
        for bad in ("", "0 1", "1 0 1 0"):
            with self.assertRaisesRegex(ValueError, "Enter exactly 3 numbers"):
                npu_sim.parse_row(bad)

    def test_non_binary_or_non_numeric(self) -> None:
        for bad in ("1 2 1", "-1 0 1", "a b c"):
            with self.assertRaisesRegex(ValueError, "Enter only 0 or 1"):
                npu_sim.parse_row(bad)


class TestValidateGrid(unittest.TestCase):
    """Tests for 3x3 binary grid validation."""

    def test_valid_grid(self) -> None:
        npu_sim.validate_grid([[1, 0, 1], [0, 1, 0], [1, 0, 1]])

    def test_invalid_dimensions(self) -> None:
        for bad in ([[1, 0], [0, 1]], [[1, 0, 1]], "not a grid"):
            with self.assertRaisesRegex(ValueError, "Not a 3x3 array"):
                npu_sim.validate_grid(bad)

    def test_invalid_cell_values(self) -> None:
        for bad in (
            [[1, 0, 1], [0, 2, 0], [1, 0, 1]],
            [[True, 0, 1], [0, 1, 0], [1, 0, 1]],
        ):
            with self.assertRaisesRegex(ValueError, "Grid values must be 0 or 1"):
                npu_sim.validate_grid(bad)


class TestMacAndClassify(unittest.TestCase):
    """Tests for Level 2 MAC scoring, classification, and penalty templates."""

    def test_background_table_cases(self) -> None:
        cases = [
            ([[1, 0, 1], [0, 1, 0], [1, 0, 1]], "X", 5, 1),
            ([[0, 1, 0], [1, 1, 1], [0, 1, 0]], "+", 1, 5),
            ([[1, 0, 1], [0, 1, 0], [1, 0, 0]], "X", 4, 1),
            ([[0, 1, 0], [1, 1, 1], [0, 1, 1]], "+", 2, 5),
            ([[1, 1, 1], [1, 1, 1], [1, 1, 1]], "UNKNOWN", 5, 5),
        ]
        for grid, expected_label, expected_x, expected_plus in cases:
            label, scores = npu_sim.classify(grid)
            self.assertEqual(label, expected_label)
            self.assertEqual(scores["X"], expected_x)
            self.assertEqual(scores["+"], expected_plus)

    def test_penalty_templates(self) -> None:
        all_ones = [[1, 1, 1], [1, 1, 1], [1, 1, 1]]
        label, scores = npu_sim.classify(all_ones, npu_sim.PENALTY_TEMPLATES)
        self.assertEqual(label, "UNKNOWN")
        self.assertEqual(scores, {"X": 1, "+": 1, "-": -3, "|": -3})

        complete_x = [[1, 0, 1], [0, 1, 0], [1, 0, 1]]
        x_label, x_scores = npu_sim.classify(complete_x, npu_sim.PENALTY_TEMPLATES)
        self.assertEqual(x_label, "X")
        self.assertEqual(x_scores["X"], 5)
        self.assertEqual(x_scores["+"], -3)


class TestJsonIO(unittest.TestCase):
    """Tests for Level 3 JSON loading and saving."""

    def test_save_and_load_roundtrip_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "sample.json")
            payload = {"patterns": [{"id": "테스트", "grid": [[1, 0, 1], [0, 1, 0], [1, 0, 1]]}]}
            npu_sim.save_json(path, payload)

            with open(path, "r", encoding="utf-8") as file:
                raw = file.read()
            self.assertIn("테스트", raw)
            self.assertNotIn("\\u", raw)
            self.assertIn("\n  ", raw)

            loaded = npu_sim.load_patterns(path)
            self.assertEqual(loaded, payload["patterns"])

    def test_missing_patterns_key_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "bad.json")
            npu_sim.save_json(path, {"wrong": []})
            with self.assertRaises(ValueError):
                npu_sim.load_patterns(path)


class TestCLIFlowAndErrors(unittest.TestCase):
    """End-to-end CLI flow tests covering Modes 1, 2, 3, and error handling."""

    def _run_cli(self, inputs: list[str], cwd: str) -> str:
        buf = io.StringIO()
        orig_cwd = os.getcwd()
        os.chdir(cwd)
        try:
            with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
                npu_sim.main()
        finally:
            os.chdir(orig_cwd)
        return buf.getvalue()

    def test_mode1_save_append_and_mode2_analyze(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_file = os.path.join(tmpdir, "data.json")
            result_file = os.path.join(tmpdir, "result.json")
            with patch.object(npu_sim, "DATA_PATH", data_file), patch.object(
                npu_sim, "RESULT_PATH", result_file
            ):
                npu_sim.save_json(
                    data_file,
                    {"patterns": [{"id": "bad_item", "grid": [[1, 0], [0, 1]]}]},
                )
                out = self._run_cli(
                    [
                        "9",
                        "3",
                        "1",
                        "0 1",
                        "1 0 1",
                        "0 1 0",
                        "1 0 1",
                        "y",
                        "my_x",
                        "2",
                        "0",
                    ],
                    tmpdir,
                )

                self.assertIn("Please choose 0, 1, 2, or 3.", out)
                self.assertIn("[Template List]", out)
                self.assertIn("Invalid input: Enter exactly 3 numbers.", out)
                self.assertIn("Saved to", out)
                self.assertIn("(2 total)", out)
                self.assertIn("bad_item: INVALID (Not a 3x3 array)", out)
                self.assertIn("my_x: X (X=5, +=1, -=1, |=1)", out)
                self.assertIn("Exiting the program.", out)

                with open(result_file, "r", encoding="utf-8") as file:
                    res = json.load(file)
                self.assertEqual(len(res["results"]), 2)
                self.assertEqual(res["results"][0]["label"], "INVALID")
                self.assertEqual(res["results"][1]["label"], "X")

    def test_missing_and_broken_data_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_file = os.path.join(tmpdir, "data.json")
            with patch.object(npu_sim, "DATA_PATH", data_file):
                out_missing = self._run_cli(["2", "0"], tmpdir)
                self.assertIn("not found.", out_missing)

                with open(data_file, "w", encoding="utf-8") as file:
                    file.write("{broken json")

                out_broken = self._run_cli(["2", "0"], tmpdir)
                self.assertIn("Failed to read", out_broken)


class TestLoggingConfiguration(unittest.TestCase):
    """Tests for optional environment-driven logging."""

    def test_debug_file_logging(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "npu_debug.log")
            try:
                with patch.dict(
                    os.environ,
                    {"NPU_LOG_LEVEL": "DEBUG", "NPU_LOG_FILE": log_path},
                    clear=False,
                ):
                    npu_sim.logger = npu_sim.configure_logging()
                    npu_sim.classify([[1, 0, 1], [0, 1, 0], [1, 0, 1]])
                    for handler in list(npu_sim.logger.handlers):
                        handler.flush()
                        handler.close()

                with open(log_path, "r", encoding="utf-8") as file:
                    content = file.read()
                self.assertIn("[DEBUG] npu_sim: Classified grid -> X", content)
            finally:
                with patch.dict(os.environ, {"NPU_LOG_LEVEL": "OFF", "NPU_LOG_FILE": ""}):
                    npu_sim.logger = npu_sim.configure_logging()


if __name__ == "__main__":
    unittest.main()
