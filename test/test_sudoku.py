
import pytest

from src.gen_doku.sudoku import Sudoku


def test_accepts_valid_puzzle(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)
    assert len(sudoku.puzzle) == 9
    assert all(len(row) == 9 for row in sudoku.puzzle)


def test_rejects_incorrect_number_of_rows(valid_puzzle):
    invalid_puzzle = valid_puzzle[:8]

    with pytest.raises(ValueError):
        Sudoku(invalid_puzzle)


def test_rejects_incorrect_number_of_columns(valid_puzzle):
    invalid_puzzle = [row.copy() for row in valid_puzzle]
    invalid_puzzle[0].pop()

    with pytest.raises(ValueError):
        Sudoku(invalid_puzzle)


@pytest.mark.parametrize("value", [-1, 10, 1.5, True])
def test_rejects_invalid_values(valid_puzzle, value):
    invalid_puzzle = [row.copy() for row in valid_puzzle]
    invalid_puzzle[0][0] = value

    with pytest.raises(ValueError):
        Sudoku(invalid_puzzle)


def test_rejects_duplicate_in_row(valid_puzzle):
    invalid_puzzle = [row.copy() for row in valid_puzzle]
    invalid_puzzle[0][1] = 5

    with pytest.raises(ValueError, match="fila"):
        Sudoku(invalid_puzzle)


def test_rejects_duplicate_in_column(valid_puzzle):
    invalid_puzzle = [row.copy() for row in valid_puzzle]
    invalid_puzzle[4][0] = 5

    with pytest.raises(ValueError, match="columna"):
        Sudoku(invalid_puzzle)


def test_rejects_duplicate_in_box(valid_puzzle):
    invalid_puzzle = [row.copy() for row in valid_puzzle]
    invalid_puzzle[2][0] = 3

    with pytest.raises(ValueError, match="bloque"):
        Sudoku(invalid_puzzle)


def test_original_puzzle_is_immutable(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)

    with pytest.raises(TypeError):
        sudoku.puzzle[0][0] = 9
