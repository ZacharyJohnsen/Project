from parser.parser import parse_model
from translator.cnf import CNFEncoder
from solver.minisat import solve_cnf


def main():
    """
    Entry point of the relational logic engine.

    Execution pipeline:
    1. Read Alloy (.als) model
    2. Parse into AST
    3. Encode into CNF
    4. Solve using MiniSAT
    5. Decode and print instance
    """

    # ============================================================
    # Load Input Model
    # ============================================================

    # Change this file path to test different models
    with open("tests/address_book.als") as f:
        model_text = f.read()

    # Parse Alloy model into AST
    ast = parse_model(model_text)

    # Initialize CNF encoder
    encoder = CNFEncoder()

    # ============================================================
    # Collect Signatures and Generate Atoms
    # ============================================================

    # Collect unique signature names
    sigs = list({item.name for item in ast if item.__class__.__name__ == "Sig"})

    # Assign one atom per signature (bounded scope)
    atoms = {}
    for sig in sigs:
        atoms[sig] = [f"{sig}0"]

    # ============================================================
    # Encode Predicates / Facts
    # ============================================================

    for item in ast:
        if hasattr(item, "body"):
            # Encode relational expression
            result_var = encoder.encode_expr(item.body)

            # Force the expression to be true (prevents trivial SAT solutions)
            encoder.clauses.append([result_var])

    # ============================================================
    # Collect Relation Definitions
    # ============================================================

    relations = []

    for item in ast:
        if item.__class__.__name__ == "Sig":
            for field in item.fields:
                rel_name, (left, right) = field
                relations.append((rel_name, left, right))

    # Generate SAT variables for all relation tuples
    rel_vars = encoder.create_relation_vars(relations, atoms)

    # Force each relation to have at least one tuple (non-empty)
    for rel_name, pairs in rel_vars.items():
        if pairs:
            clause = [var_id for (var_id, a, b) in pairs]
            encoder.clauses.append(clause)

    # ============================================================
    # Solve CNF with MiniSAT
    # ============================================================

    clauses = encoder.get_cnf()
    sat, model = solve_cnf(clauses)

    # ============================================================
    # Decode and Print Result
    # ============================================================

    if sat:
        print("SAT: Found instance\n")
        print("Instance:")

        # Track which atoms belong to each signature
        instance = {sig: [] for sig in sigs}

        # Decode membership variables
        for var in model:
            if var > 0:  # only true variables
                name = encoder.get_var_name(var)

                if name and isinstance(name, tuple) and name[0] == "member":
                    _, sig, atom = name

                    # Safety check (ignore malformed entries)
                    if sig in instance:
                        instance[sig].append(atom)

        # Print signature sets
        for sig in sigs:
            elems = ", ".join(instance[sig])
            print(f"  {sig} = {{{elems}}}")

        # --------------------------------------------------------
        # Decode and print relations (tuples)
        # --------------------------------------------------------

        for rel_name, pairs in rel_vars.items():
            tuples = []

            for var_id, a, b in pairs:
                # Check if this tuple is selected in the SAT model
                if var_id in model:
                    tuples.append(f"({a}, {b})")

            print(f"  {rel_name} = {{{', '.join(tuples)}}}")

    else:
        print("UNSAT: No solution")


# ================================================================
# Program Entry Point
# ================================================================

if __name__ == "__main__":
    main()