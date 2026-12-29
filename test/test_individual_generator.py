
import random

from src.gen_doku.sudoku import Sudoku
from src.gen_doku.individual_generator import IndividualGenerator


def test_generates_complete_individual(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)
    generator = IndividualGenerator(sudoku)

    individual = generator.generate_individual()

    assert len(individual) == 9
    assert all(len(row) == 9 for row in individual)

    for row in individual:
        assert set(row) == set(range(1, 10))


def test_preserves_original_clues(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)
    generator = IndividualGenerator(sudoku)

    individual = generator.generate_individual()

    for row in range(9):
        for col in range(9):

            original_value = sudoku.puzzle[row][col]

            if original_value != 0:
                assert individual[row][col] == original_value


def test_does_not_modify_original_puzzle(valid_puzzle):
    original_copy = [row.copy() for row in valid_puzzle]

    sudoku = Sudoku(valid_puzzle)
    generator = IndividualGenerator(sudoku)

    generator.generate_individual()

    assert valid_puzzle == original_copy


def test_generation_is_reproducible(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)

    generator_1 = IndividualGenerator(
        sudoku,
        rng=random.Random(42)
    )

    generator_2 = IndividualGenerator(
        sudoku,
        rng=random.Random(42)
    )

    individual_1 = generator_1.generate_individual()
    individual_2 = generator_2.generate_individual()

    assert individual_1 == individual_2
