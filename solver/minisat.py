from pysat.solvers import Minisat22

def solve_cnf(clauses):
    solver = Minisat22()

    for clause in clauses:
        solver.add_clause(clause)

    sat = solver.solve()

    if sat:
        model = solver.get_model()
        return True, model
    else:
        return False, None
