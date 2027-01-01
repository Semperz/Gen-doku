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

'''
TESTS DE LA SELECCIÓN 
'''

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

'''
    TESTS DE EL CRUCE DE PADRES
'''

# Comprueba que el cruce genera dos hijos.
def test_crossover_returns_two_children(genetic_algorithm, solved_individual):
    parent1 = [row.copy() for row in solved_individual]
    parent2 = [row.copy() for row in solved_individual]

    child1, child2 = genetic_algorithm.crossover(parent1, parent2)

    assert len(child1) == 9
    assert len(child2) == 9


# Comprueba que cada fila de los hijos procede de uno de los dos padres.
def test_crossover_inherits_rows_from_parents(genetic_algorithm, solved_individual):
    parent1 = [row.copy() for row in solved_individual]
    parent2 = [row.copy() for row in solved_individual]

    child1, child2 = genetic_algorithm.crossover(parent1, parent2)

    for row in range(9):
        assert child1[row] == parent1[row] or child1[row] == parent2[row]
        assert child2[row] == parent1[row] or child2[row] == parent2[row]


# Comprueba que los hijos conservan filas válidas sin números repetidos.
def test_crossover_preserves_valid_rows(genetic_algorithm, solved_individual):
    parent1 = [row.copy() for row in solved_individual]
    parent2 = [row.copy() for row in solved_individual]

    child1, child2 = genetic_algorithm.crossover(parent1, parent2)

    for child in [child1, child2]:
        for row in child:
            assert sorted(row) == list(range(1, 10))


# Comprueba que el cruce no modifica los individuos padres.
def test_crossover_does_not_modify_parents(genetic_algorithm, solved_individual):
    parent1 = [row.copy() for row in solved_individual]
    parent2 = [row.copy() for row in solved_individual]

    original_parent1 = [row.copy() for row in parent1]
    original_parent2 = [row.copy() for row in parent2]

    genetic_algorithm.crossover(parent1, parent2)

    assert parent1 == original_parent1
    assert parent2 == original_parent2


# Comprueba que el cruce rechaza individuos con dimensiones incorrectas.
def test_crossover_rejects_invalid_dimensions(genetic_algorithm, solved_individual):
    parent1 = [[1, 2, 3]]
    parent2 = [row.copy() for row in solved_individual]

    with pytest.raises(ValueError):
        genetic_algorithm.crossover(parent1, parent2)


# Comprueba que el cruce rechaza individuos con valores no válidos.
def test_crossover_rejects_invalid_values(genetic_algorithm, solved_individual):
    parent1 = [row.copy() for row in solved_individual]
    parent2 = [row.copy() for row in solved_individual]

    parent1[0][0] = 0

    with pytest.raises(ValueError):
        genetic_algorithm.crossover(parent1, parent2)

    '''
        TESTS DE LA MUTACIÓN DE INDIVIDUOS
    '''

    # Comprueba que la mutación devuelve un individuo con 9 filas y 9 columnas.
def test_mutation_returns_valid_dimensions(genetic_algorithm, solved_individual):
    mutated = genetic_algorithm.mutate(solved_individual)

    assert len(mutated) == 9

    for row in mutated:
        assert len(row) == 9


# Comprueba que con una tasa de mutación de 0 el individuo no cambia.
def test_mutation_rate_zero_does_not_change_individual(genetic_algorithm, solved_individual):
    mutated = genetic_algorithm.mutate(solved_individual, mutation_rate=0)

    assert mutated == solved_individual


# Comprueba que la mutación conserva los números del 1 al 9 en cada fila.
def test_mutation_preserves_valid_rows(genetic_algorithm, solved_individual):
    mutated = genetic_algorithm.mutate(solved_individual, mutation_rate=1)

    for row in mutated:
        assert sorted(row) == list(range(1, 10))


# Comprueba que la mutación no modifica las pistas originales del Sudoku.
def test_mutation_preserves_original_clues(genetic_algorithm, solved_individual):
    mutated = genetic_algorithm.mutate(solved_individual, mutation_rate=1)

    original_puzzle = genetic_algorithm._sudoku.puzzle

    for row in range(9):
        for col in range(9):
            if original_puzzle[row][col] != 0:
                assert mutated[row][col] == original_puzzle[row][col]


# Comprueba que la mutación no modifica el individuo original.
def test_mutation_does_not_modify_original(genetic_algorithm, solved_individual):
    original = [row.copy() for row in solved_individual]

    genetic_algorithm.mutate(solved_individual, mutation_rate=1)

    assert solved_individual == original


# Comprueba que la mutación devuelve una copia independiente del individuo.
def test_mutation_returns_independent_copy(genetic_algorithm, solved_individual):
    mutated = genetic_algorithm.mutate(solved_individual, mutation_rate=0)

    mutated[0][0] = 9 if mutated[0][0] != 9 else 8

    assert mutated != solved_individual


# Comprueba que se rechaza una tasa de mutación negativa.
def test_mutation_rejects_negative_rate(genetic_algorithm, solved_individual):
    with pytest.raises(ValueError):
        genetic_algorithm.mutate(solved_individual, mutation_rate=-0.1)


# Comprueba que se rechaza una tasa de mutación superior a 1.
def test_mutation_rejects_rate_greater_than_one(genetic_algorithm, solved_individual):
    with pytest.raises(ValueError):
        genetic_algorithm.mutate(solved_individual, mutation_rate=1.1)


# Comprueba que se rechaza un individuo con dimensiones incorrectas.
def test_mutation_rejects_invalid_dimensions(genetic_algorithm):
    invalid_individual = [[1, 2, 3]]

    with pytest.raises(ValueError):
        genetic_algorithm.mutate(invalid_individual)


# Comprueba que se rechaza un individuo con valores no válidos.
def test_mutation_rejects_invalid_values(genetic_algorithm, solved_individual):
    invalid_individual = [row.copy() for row in solved_individual]
    invalid_individual[0][0] = 0

    with pytest.raises(ValueError):
        genetic_algorithm.mutate(invalid_individual)