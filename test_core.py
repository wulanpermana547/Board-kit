import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from board import add_card, load_board, main, move_card, save_board


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "board.json"

    def test_missing_board_is_empty(self):
        self.assertEqual(load_board(self.path), [])
        self.assertFalse(self.path.exists())

    def test_add_and_roundtrip(self):
        cards = []
        first = add_card(cards, "  Plan release  ")
        second = add_card(cards, "Ship café update")
        self.assertEqual(first, {"id": 1, "title": "Plan release", "status": "todo"})
        self.assertEqual(second["id"], 2)
        save_board(self.path, cards)
        self.assertEqual(load_board(self.path), cards)

    def test_move_and_invalid_operations(self):
        cards = []
        add_card(cards, "Write docs")
        move_card(cards, 1, "doing")
        self.assertEqual(cards[0]["status"], "doing")
        move_card(cards, 1, "done")
        with self.assertRaises(ValueError):
            move_card(cards, 1, "blocked")
        with self.assertRaises(ValueError):
            move_card(cards, 99, "todo")
        with self.assertRaises(ValueError):
            add_card(cards, "  ")
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]["status"], "done")

    def test_rejects_bad_storage(self):
        for content in ('{', '{}', '[null]',
                        '[{"id": 1, "title": "Task", "status": "lost"}]'):
            with self.subTest(content=content):
                self.path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_board(self.path)

    def test_cli_workflow(self):
        prefix = ["--file", str(self.path)]
        self.assertEqual(main(prefix + ["add", "Build board"]), 0)
        self.assertEqual(main(prefix + ["move", "1", "doing"]), 0)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(prefix + ["list"]), 0)
        self.assertEqual(output.getvalue(), "1 [doing] Build board\n")


if __name__ == "__main__":
    unittest.main()
