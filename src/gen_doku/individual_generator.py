
import random
from src.gen_doku.sudoku import Sudoku


type Individual = list[list[int]]


class IndividualGenerator:

    def __init__(self, sudoku: Sudoku, rng: random.Random | None = None) -> None:
        self._sudoku = sudoku
        self._rng = rng if rng is not None else random.Random()

    def generate_individual(self) -> Individual:
        """
        Genera un individuo completo a partir del Sudoku original.
        Es imprescindible que las pistas originales permanezcan en sus posiciones.
        """

        individual = []

        for original_row in self._sudoku.puzzle:

            # Numeros faltantes en la fila original.
            missing_numbers = [number for number in range(1, 10) if number not in original_row]

            # Shuffle para los faltantes
            self._rng.shuffle(missing_numbers)

            # Sustituir los ceros del original.
            missing_iterator = iter(missing_numbers)
            new_row = [value if value != Sudoku.EMPTY else next(missing_iterator) for value in original_row]
            individual.append(new_row)

        return individual
