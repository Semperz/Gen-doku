import random
from src.gen_doku.sudoku import Sudoku
from src.gen_doku.individual_generator import IndividualGenerator, Individual


type Population = list[Individual]


class GeneticAlgorithm:

    # Puntación a maximizar: 9 filas + 9 columnas + 9 bloques = 27 unidades * 8 conflictos posibles por unidad = 216
    MAX_FITNESS = 216

    def __init__(self, sudoku: Sudoku, population_size: int = 100,  rng: random.Random | None = None) -> None:
        if population_size <= 0:
            raise ValueError("El tamaño de la población debe ser mayor que cero.")
        self._sudoku = sudoku
        self._population_size = population_size
         # Generador de números aleatorios
        self._rng = rng if rng is not None else random.Random()
        self._individual_generator = IndividualGenerator(sudoku, self._rng)

    def generate_initial_population(self) -> Population:
        """
        Genera la población inicial del algoritmo genético.
        """
        return [self._individual_generator.generate_individual() for _ in range(self._population_size)]

    def calculate_fitness(self, individual: Individual) -> int:
        """
        Calcula el fitness de un individuo.
        Evalúa las 9 filas, las 9 columnas y los 9 bloques 3x3.
        """
        self._validate_individual(individual)
        total_conflicts = 0
        
        # Filas
        for row in individual:
            total_conflicts += self._count_unit_conflicts(row)

        # Columnas
        for col in range(Sudoku.SIZE):
            column = [individual[row][col] for row in range(Sudoku.SIZE)]
            total_conflicts += self._count_unit_conflicts(column)

        # Bloques 3x3
        for box_row in range(0, Sudoku.SIZE, Sudoku.BOX_SIZE):
            for box_col in range(0, Sudoku.SIZE, Sudoku.BOX_SIZE):
                box = []
                for row in range(box_row, box_row + Sudoku.BOX_SIZE):
                    for col in range( box_col, box_col + Sudoku.BOX_SIZE):
                        box.append(individual[row][col])
                total_conflicts += self._count_unit_conflicts(box)

        return self.MAX_FITNESS - total_conflicts

    @staticmethod
    def _count_unit_conflicts(unit: list[int]) -> int:
        """
        Cuenta los conflictos de una fila, columna o bloque.
        """
        return Sudoku.SIZE - len(set(unit))

    @staticmethod
    def _validate_individual(individual: Individual) -> None:
        """
        Comprueba que el individuo tenga una estructura 9x9
        valida de Sudoku.
        """
        if len(individual) != Sudoku.SIZE:
            raise ValueError("El individuo debe tener exactamente 9 filas.")

        for row in individual:
            if len(row) != Sudoku.SIZE:
                raise ValueError("Cada fila del individuo debe tener 9 columnas.")
            for value in row:
                if (not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 9):
                    raise ValueError("Los valores del individuo deben ser enteros entre 1 y 9.")

    '''
        SELECCIÓN DE INDIVIDUOS
    '''

    def tournament_selection(
    self,
    population: Population,
    tournament_size: int = 3
    ) -> Individual:
        """
        Selecciona un individuo mediante selección por torneo.

        Se seleccionan varios individuos aleatorios y gana
        aquel que tenga el fitness más alto.
        """

        if not population:
            raise ValueError("La población no puede estar vacía.")

        if tournament_size <= 0:
            raise ValueError("El tamaño del torneo debe ser mayor que cero.")

        if tournament_size > len(population):
            raise ValueError("El tamaño del torneo no puede superar la población.")

        # Seleccionar individuos aleatorios sin repetir dentro del torneo.
        tournament = self._rng.sample(population, k=tournament_size)

        # Devolver el individuo con mayor fitness.
        return max(tournament, key=self.calculate_fitness)

    
    def select_parents(
    self,
    population: Population,
    parents_size: int = 40,
    tournament_size: int = 3
    ) -> Population:
        """
        Selecciona los padres mediante selección por torneo.
        """

        if parents_size <= 0:
            raise ValueError("El número de padres debe ser mayor que cero.")

        return [
            self.tournament_selection(population, tournament_size)
            for _ in range(parents_size)
        ]

    '''
        CRUCE DE INDIVIDUOS
    '''

    def crossover(
    self,
    parent1: Individual,
    parent2: Individual
    ) -> tuple[Individual, Individual]:
        """
        Realiza un cruce uniforme por filas entre dos padres.

        Cada fila del hijo se hereda aleatoriamente de uno
        de los dos padres.

        El segundo hijo recibe la fila del padre contrario.
        """

        self._validate_individual(parent1)
        self._validate_individual(parent2)

        child1 = []
        child2 = []

        for row in range(Sudoku.SIZE):

            if self._rng.random() < 0.5:
                child1.append(parent1[row].copy())
                child2.append(parent2[row].copy())
            else:
                child1.append(parent2[row].copy())
                child2.append(parent1[row].copy())

        return child1, child2

    '''
        MUTACIÓN DE INDIVIDUOS
    '''

    def mutate(
        self,
        individual: Individual,
        mutation_rate: float = 0.1
    ) -> Individual:
        """
        Realiza una mutación mediante intercambio de dos posiciones
        vacías dentro de una misma fila.

        Cada fila tiene una probabilidad mutation_rate de mutar.
        Las pistas originales del Sudoku permanecen intactas.
        """

        self._validate_individual(individual)

        if not 0 <= mutation_rate <= 1:
            raise ValueError("La tasa de mutación debe estar entre 0 y 1.")

        # Crear una copia para no modificar el individuo original.
        mutated = [row.copy() for row in individual]

        # Recorrer las filas del individuo.
        for row in range(Sudoku.SIZE):

            # Comprobar si esta fila va a mutar.
            if self._rng.random() < mutation_rate:

                # Obtener las posiciones vacías del Sudoku original.
                empty_positions = [
                    col
                    for col in range(Sudoku.SIZE)
                    if self._sudoku.puzzle[row][col] == Sudoku.EMPTY
                ]

                # Para intercambiar necesitamos al menos dos posiciones.
                if len(empty_positions) >= 2:

                    # Seleccionar dos posiciones diferentes.
                    pos1, pos2 = self._rng.sample(empty_positions, k=2)

                    # Intercambiar sus valores.
                    mutated[row][pos1], mutated[row][pos2] = (
                        mutated[row][pos2],
                        mutated[row][pos1]
                    )

        return mutated