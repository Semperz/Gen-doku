from src.gen_doku.sudoku import Sudoku
from src.gen_doku.individual_generator import IndividualGenerator, Individual


type Population = list[Individual]


class GeneticAlgorithm:

    # Puntación a maximizar: 9 filas + 9 columnas + 9 bloques = 27 unidades * 8 conflictos posibles por unidad = 216
    MAX_FITNESS = 216

    def __init__(self, sudoku: Sudoku, population_size: int = 100):
        if population_size <= 0:
            raise ValueError("El tamaño de la población debe ser mayor que cero.")
        self._sudoku = sudoku
        self._population_size = population_size
        self._individual_generator = IndividualGenerator(sudoku)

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
