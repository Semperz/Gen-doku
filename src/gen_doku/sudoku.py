from collections.abc import Sequence

# Definición de tipos (con type por ser python 3.12+)
type Row = tuple[int, ...]
type Puzzle = tuple[Row, ...]


class Sudoku:
    SIZE = 9
    BOX_SIZE = 3
    EMPTY = 0
    
    def __init__(self, puzzle: Sequence[Sequence[int]]):
        self._puzzle = self._validate_puzzle(puzzle)

    @property
    def puzzle(self) -> Puzzle:
        """
        Devuelve el tablero original.
        """
        return self._puzzle


    def _validate_puzzle(self, puzzle: Sequence[Sequence[int]]) -> Puzzle:
        if len(puzzle) != self.SIZE:
            raise ValueError("El Sudoku debe tener exactamente 9 filas.")

        for row in puzzle:
            if len(row) != self.SIZE:
                raise ValueError("Cada fila debe tener exactamente 9 columnas.")

            for value in row:
                if (not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 9):
                    raise ValueError("Los valores deben ser enteros entre 0 y 9.")

        board = tuple(tuple(row) for row in puzzle)

        # Filas
        for index, row in enumerate(board):
            self._check_unit(row, f"fila {index + 1}")

        # Columnas
        for col in range(self.SIZE):
            column = [
                board[row][col]
                for row in range(self.SIZE)
            ]
            self._check_unit(column, f"columna {col + 1}")

        # Bloques 3x3
        for box_row in range(0, self.SIZE, self.BOX_SIZE):
            for box_col in range(0, self.SIZE, self.BOX_SIZE):

                box = []
                for row in range(box_row, box_row + self.BOX_SIZE):
                    for col in range(box_col, box_col + self.BOX_SIZE):
                        box.append(board[row][col])
                self._check_unit(box, f"bloque ({box_row // 3 + 1}, {box_col // 3 + 1})")

        return board

    @staticmethod
    def _check_unit(values: Sequence[int], unit_name: str) -> None:
        """
        Comprueba que una fila, columna o bloque no tengan números repetidos entre sí.
        """

        numbers = [value for value in values if value != 0]

        if len(numbers) != len(set(numbers)):
            raise ValueError(f"El Sudoku contiene números repetidos en {unit_name}.")
