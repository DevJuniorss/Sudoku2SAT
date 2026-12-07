
from pysat.solvers import Glucose4
from itertools import combinations

SIZE = 9
BOX_SIZE = 3


# Mapeando as varieaveis, colunas, linhas e blocos para os atomos/literais...
def variable(row, col, value):
    return 81 * row + 9 * col + value


# Primeira regra: cada um deve ter exatamente um valor, nem mais nem menos.

def add_cell_constraints(solver):
    for row in range(SIZE):
        for col in range(SIZE):

            literals = [
                variable(row, col, value)
                for value in range(1, SIZE + 1)
            ]

            # Pelo menos um valor
            solver.add_clause(literals)

            # No maximo um valor
            for a, b in combinations(literals, 2):
                solver.add_clause([-a, -b])

# O codigo a cima basicamente garante que não vai ficar nenhum valor repetido ou sem valor...


# Segunda regra: ter numeros iguais na mesma linha.

def add_row_constraints(solver):
    for row in range(SIZE):
        for value in range(1, SIZE + 1):

            literals = [
                variable(row, col, value)
                for col in range(SIZE)
            ]

            for a, b in combinations(literals, 2):
                solver.add_clause([-a, -b])

# Basicamente sem repetições de literais nas linhas

# Terceora regra: não ter numeros iguais na mesma coluna.

def add_column_constraints(solver):
    for col in range(SIZE):
        for value in range(1, SIZE + 1):

            literals = [
                variable(row, col, value)
                for row in range(SIZE)
            ]

            for a, b in combinations(literals, 2):
                solver.add_clause([-a, -b])

# Aqui verifica as colunas, eu tentei fazer uma função só para  mas não consegui... 
# pelo que pesquisei nos links  isso aumentaria a complexidade por conta da combinatoria de clausulas, aumentando para 3-sat...
# Não sei se foi isso mesmo... 

# REGRA 4: NAO REPETIR VALORES NOS QUADRANTES
def add_box_constraints(solver):
    for box_row in range(0, SIZE, BOX_SIZE):
        for box_col in range(0, SIZE, BOX_SIZE):
            for value in range(1, SIZE + 1):

                literals = [
                    variable(row, col, value)
                    for row in range(box_row, box_row + BOX_SIZE)
                    for col in range(box_col, box_col + BOX_SIZE)
                ]

                for a, b in combinations(literals, 2):
                    solver.add_clause([-a, -b])


# Chamada inicial para adicionar os valores...
def add_initial_values(solver, board):
    for row in range(SIZE):
        for col in range(SIZE):

            value = board[row][col]

            if value != 0:
                solver.add_clause([
                    variable(row, col, value)
                ])


# Validando se a entrada não foi errada...
def validate_board(board):
    if len(board) != SIZE:
        raise ValueError("O Sudoku ddeve ter 9 linhas.")

    for row in board:
        if len(row) != SIZE:
            raise ValueError("Cada linha deve ter 9 colunas.")

        for value in row:
            if type(value) is not int or not 0 <= value <= 9:
                raise ValueError("Os valores devem ser numeros de 0 a 9.")


# Resolvendo o Sudoku com o solver Glucose4
def solve_sudoku(board):
    validate_board(board)

    with Glucose4() as solver:

        # Construtor de formulas proposicional/clausulas
        add_cell_constraints(solver)
        add_row_constraints(solver)
        add_column_constraints(solver)
        add_box_constraints(solver)
        add_initial_values(solver, board)

        # Verificar satisfatibilidade
        if not solver.solve():
            return None

        # Obter as proposicoes verdadeiras
        model = solver.get_model()

        true_literals = {
            literal for literal in model
            if literal > 0
        }

        # Construir a matriz da solucao
        solution = [
            [0 for _ in range(SIZE)]
            for _ in range(SIZE)
        ]

        for row in range(SIZE):
            for col in range(SIZE):
                for value in range(1, SIZE + 1):

                    if variable(row, col, value) in true_literals:
                        solution[row][col] = value
                        break

        return solution


# Isso aqui eu pedi ajuda para a IA para deixar mais legivel no Output, antes eu tinha usado | (pipe) e _ para dividir mas ficava muito feio...
def print_board(board):
    separator = "+-------+-------+-------+"

    for row in range(SIZE):

        if row % BOX_SIZE == 0:
            print(separator)

        for col in range(SIZE):

            if col % BOX_SIZE == 0:
                print("| ", end="")

            value = board[row][col]

            print(value if value != 0 else ".", end=" ")
        
        print("|")

    print(separator)


# FUNCAO PRINCIPAL
def main():

    # Sudoku 1
    sudoku = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]

    #sudoku = [
    #[5, 3, 0, 0, 7, 0, 0, 0, 5],
    #[6, 0, 0, 1, 9, 5, 0, 0, 0],
    #[0, 9, 8, 0, 0, 0, 0, 6, 0],
    #[8, 0, 0, 0, 6, 0, 0, 0, 3],
    #[4, 0, 0, 8, 0, 3, 0, 0, 1],
    #[7, 0, 0, 0, 2, 0, 0, 0, 6],
    #[0, 6, 0, 0, 0, 0, 2, 8, 0],
    #[0, 0, 0, 4, 1, 9, 0, 0, 5],
    #[0, 0, 0, 0, 8, 0, 0, 7, 9]
    #]

    print("SUDOKU ORIGINAL:")
    print_board(sudoku)

    solution = solve_sudoku(sudoku)

    if solution is None:
        print("\nUNSAT: O Sudoku nao possui solucao.")

    else:
        print("\nSAT: Solucao encontrada!")
        print_board(solution)


if __name__ == "__main__":
    main()