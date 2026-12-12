import random

from Game.board import EnglishBoard, CellState, DiamondBoard, HexagonBoard


class TestEnglishBoard:
    def setup_method(self):
        self.board = EnglishBoard(7)

    def test_peg_count_on_new_board(self):
        assert self.board.peg_count() == 32

    def test_center_is_empty(self):
        assert self.board.get_cell(3, 3) == CellState.EMPTY

    def test_corner_is_not_part_of_board(self):
        assert self.board.get_cell(0, 0) == CellState.INVALID

import pytest

ERROR_MESSAGE = "Size must be an odd number from 7 to 21"


class TestBoardSizeValidation:
    @pytest.mark.parametrize("size", [7, 9, 15, 21])
    def test_valid_odd_size_is_accepted(self, size):
        board = EnglishBoard(size)
        assert board.size == size

    @pytest.mark.parametrize("size", [8, 10, 20])
    def test_even_size_is_rejected(self, size):
        with pytest.raises(ValueError, match=ERROR_MESSAGE):
            EnglishBoard(size)

    @pytest.mark.parametrize("size", [-7, 1, 5, 23, 101])
    def test_out_of_range_odd_size_is_rejected(self, size):
        with pytest.raises(ValueError, match=ERROR_MESSAGE):
            EnglishBoard(size)

    def test_non_integer_float_is_rejected(self):
        with pytest.raises(ValueError, match=ERROR_MESSAGE):
            EnglishBoard(9.5)

    @pytest.mark.parametrize("size", ["9", "abc"])
    def test_string_is_rejected(self, size):
        with pytest.raises(ValueError, match=ERROR_MESSAGE):
            EnglishBoard(size)

    def test_none_is_rejected(self):
        with pytest.raises(ValueError, match=ERROR_MESSAGE):
            EnglishBoard(None)

    def test_empty_string_is_rejected(self):
        with pytest.raises(ValueError, match=ERROR_MESSAGE):
            EnglishBoard("")

class TestBoardShapes:
    def test_diamond_has_24_pegs_at_size_7(self):
        assert DiamondBoard(7).peg_count() == 24

    def test_hexagon_has_32_pegs_at_size_7(self):
        assert HexagonBoard(7).peg_count() == 32

    def test_hexagon_differs_from_diamond(self):
        # (0, 2) is on the hexagon's wide top edge but outside the diamond
        assert HexagonBoard(7).get_cell(0, 2) == CellState.PEG
        assert DiamondBoard(7).get_cell(0, 2) == CellState.INVALID


class TestBoardRandomize:
    def test_randomize_keeps_peg_and_hole_counts(self):
        board = EnglishBoard(7)
        board.set_cell(3, 1, CellState.EMPTY)
        board.set_cell(1, 3, CellState.EMPTY)
        pegs = board.peg_count()
        holes = sum(row.count(CellState.EMPTY) for row in board.grid)
        board.randomize(random.Random(5))
        assert board.peg_count() == pegs
        assert sum(row.count(CellState.EMPTY) for row in board.grid) == holes

    def test_randomize_never_touches_cells_off_the_board(self):
        board = HexagonBoard(9)
        invalid_before = {(r, c) for r in range(9) for c in range(9)
                          if board.get_cell(r, c) == CellState.INVALID}
        board.randomize(random.Random(5))
        invalid_after = {(r, c) for r in range(9) for c in range(9)
                         if board.get_cell(r, c) == CellState.INVALID}
        assert invalid_before == invalid_after


class TestBoardSnapshotAndEncoding:
    def test_restore_puts_back_the_snapshot(self):
        board = EnglishBoard(7)
        saved = board.snapshot()
        board.set_cell(3, 1, CellState.EMPTY)
        board.restore(saved)
        assert board.get_cell(3, 1) == CellState.PEG
        assert board.get_cell(3, 3) == CellState.EMPTY

    def test_snapshot_is_a_copy_not_a_view(self):
        board = EnglishBoard(7)
        saved = board.snapshot()
        board.set_cell(3, 1, CellState.EMPTY)
        assert saved[3][1] == CellState.PEG

    def test_to_rows_describes_the_opening_board(self):
        rows = EnglishBoard(7).to_rows()
        assert rows[0] == "xxoooxx"
        assert rows[3] == "ooo.ooo"

    def test_load_rows_round_trips_a_shuffled_board(self):
        board = HexagonBoard(9)
        board.randomize(random.Random(8))
        other = HexagonBoard(9)
        other.load_rows(board.to_rows())
        assert other.grid == board.grid

    def test_load_rows_with_wrong_size_changes_nothing(self):
        board = EnglishBoard(7)
        before = board.snapshot()
        with pytest.raises(ValueError):
            board.load_rows(["ooo"] * 3)
        assert board.grid == before

    def test_load_rows_with_a_peg_off_the_board_changes_nothing(self):
        board = EnglishBoard(7)
        before = board.snapshot()
        rows = board.to_rows()
        rows[0] = "ooooooo"  # the corners are not part of the English board
        with pytest.raises(ValueError):
            board.load_rows(rows)
        assert board.grid == before
