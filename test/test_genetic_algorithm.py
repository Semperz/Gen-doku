import pytest

from src.gen_doku.sudoku import Sudoku
from src.gen_doku.genetic_algorithm import GeneticAlgorithm


def test_solved_individual_has_maximum_fitness(genetic_algorithm, solved_individual):
    fitness = genetic_algorithm.calculate_fitness(solved_individual)
    assert fitness == 216


def test_invalid_rows_reduce_fitness(genetic_algorithm, solved_individual):
    solved_individual[0][0] = solved_individual[0][1]
    fitness = genetic_algorithm.calculate_fitness(solved_individual)

    assert fitness < 216


def test_invalid_columns_reduce_fitness(genetic_algorithm, solved_individual):
    solved_individual[0][0] = solved_individual[1][0]
    fitness = genetic_algorithm.calculate_fitness(solved_individual)

    assert fitness < 216


def test_invalid_boxes_reduce_fitness(genetic_algorithm, solved_individual):
    solved_individual[0][0] = solved_individual[1][1]
    fitness = genetic_algorithm.calculate_fitness(solved_individual)

    assert fitness < 216


def test_population_has_expected_size(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)
    algorithm = GeneticAlgorithm(sudoku, population_size=20)
    population = algorithm.generate_initial_population()

    assert len(population) == 20


def test_rejects_empty_population(valid_puzzle):
    sudoku = Sudoku(valid_puzzle)

    with pytest.raises(ValueError):
        GeneticAlgorithm(sudoku, population_size=0)


@pytest.mark.parametrize("invalid_value", [0, 10, -1, 1.5, True])
def test_rejects_invalid_individual_values(genetic_algorithm, solved_individual, invalid_value):
    solved_individual[0][0] = invalid_value

    with pytest.raises(ValueError):
        genetic_algorithm.calculate_fitness(solved_individual)


def test_rejects_incorrect_individual_dimensions(genetic_algorithm):
    invalid_individual = [[1, 2, 3]]

    with pytest.raises(ValueError):
        genetic_algorithm.calculate_fitness(invalid_individual)
