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

# Comprueba que la selección por torneo devuelve un individuo perteneciente a la población.
def test_tournament_selection_returns_an_individual(genetic_algorithm, solved_individual):
    population = [
        solved_individual,
        solved_individual.copy(),
        solved_individual.copy()
    ]

    winner = genetic_algorithm.tournament_selection(population)

    assert winner in population


# Comprueba que el torneo selecciona al individuo con mayor fitness cuando participan todos los individuos.
def test_tournament_selection_returns_best_individual(
    genetic_algorithm,
    solved_individual
):
    # Individuo correcto: tiene el fitness máximo de 216.
    individual_1 = [row.copy() for row in solved_individual]

    # Creamos una copia y provocamos un conflicto en una fila.
    individual_2 = [row.copy() for row in solved_individual]
    individual_2[0][0] = individual_2[0][1]

    # Creamos otra copia y provocamos otro conflicto.
    individual_3 = [row.copy() for row in solved_individual]
    individual_3[0][0] = individual_3[0][2]

    population = [individual_1, individual_2, individual_3]

    winner = genetic_algorithm.tournament_selection(
        population,
        tournament_size=3
    )

    assert winner is individual_1

# Comprueba que la selección por torneo rechaza una población vacía.
def test_tournament_selection_rejects_empty_population(genetic_algorithm):
    with pytest.raises(ValueError):
        genetic_algorithm.tournament_selection([])


# Comprueba que la selección por torneo rechaza tamaños de torneo iguales o inferiores a cero.
@pytest.mark.parametrize("tournament_size", [0, -1])
def test_tournament_selection_rejects_invalid_tournament_size(
    genetic_algorithm,
    solved_individual,
    tournament_size
):
    population = [solved_individual]

    with pytest.raises(ValueError):
        genetic_algorithm.tournament_selection(
            population,
            tournament_size=tournament_size
        )


# Comprueba que la selección por torneo rechaza un tamaño superior al número de individuos de la población.
def test_tournament_selection_rejects_tournament_larger_than_population(
    genetic_algorithm,
    solved_individual
):
    population = [solved_individual]

    with pytest.raises(ValueError):
        genetic_algorithm.tournament_selection(
            population,
            tournament_size=2
        )