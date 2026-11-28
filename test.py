import io
import runpy
import sys
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch


class LibraryApplicationTests(unittest.TestCase):
    def run_application(self, inputs, query_results):
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor
        cursor.fetchall.side_effect = query_results

        database_module = types.ModuleType("connect_database")
        database_module.conn = connection
        output = io.StringIO()
        script_path = Path(__file__).with_name("__main__.py")

        with (
            patch.dict(sys.modules, {"connect_database": database_module}),
            patch("builtins.input", side_effect=inputs),
            redirect_stdout(output),
            self.assertRaises(KeyboardInterrupt),
        ):
            runpy.run_path(str(script_path), run_name="__main__")

        return connection, cursor, output.getvalue()

    def test_runs_all_four_queries_and_displays_results(self):
        connection, cursor, output = self.run_application(
            ["1", "Tagore", "2", "3", "4", KeyboardInterrupt()],
            [
                [("Rabindranath Tagore", "Gitanjali")],
                [(1, "Rahul Sharma", "2026-11-15")],
                [("Gitanjali", 3)],
                [(2, "Amit Das")],
            ],
        )

        self.assertEqual(cursor.execute.call_count, 4)
        self.assertEqual(connection.commit.call_count, 4)
        self.assertIn("Book Name: Gitanjali", output)
        self.assertIn("Member Name: Rahul Sharma", output)
        self.assertIn("Book Title: Gitanjali", output)
        self.assertIn("Member Name: Amit Das", output)
        connection.close.assert_called_once()

    def test_invalid_menu_inputs_show_helpful_messages(self):
        connection, cursor, output = self.run_application(
            ["not a number", "9", KeyboardInterrupt()],
            [],
        )

        self.assertIn("Please enter a number from 1 to 4.", output)
        self.assertIn("Invalid choice. Please enter a number from 1 to 4.", output)
        cursor.execute.assert_not_called()
        connection.close.assert_called_once()

    def test_empty_author_results_roll_back_and_show_message(self):
        connection, _, output = self.run_application(
            ["1", "Unknown", KeyboardInterrupt()],
            [[]],
        )

        self.assertIn("The author is not found", output)
        connection.rollback.assert_called_once()
        connection.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
