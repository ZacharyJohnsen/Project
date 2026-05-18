class CNFEncoder:
    """
    Encodes relational logic expressions into CNF (Conjunctive Normal Form)
    for SAT solving.

    Core responsibilities:
    - Map abstract relational concepts to Boolean variables
    - Generate CNF clauses enforcing logical relationships
    """

    def __init__(self):
        self.var_counter = 1
        self.var_map = {}   # maps semantic keys -> unique SAT variable int
        self.clauses = []  # list of CNF clauses

    # ============================================================
    # Variable Management
    # ============================================================

    def new_var(self, key):
        """
        Assign a unique SAT variable to a given semantic key.
        Example keys:
            ('member', 'Person', 'Person0')
            ('rel', 'contains', 'Dir0', 'File0')
            ('union', a, b)
        """
        if key not in self.var_map:
            self.var_map[key] = self.var_counter
            self.var_counter += 1
        return self.var_map[key]

    # ============================================================
    # Encoding Basic Relational Operators
    # ============================================================

    def encode_union(self, a, b):
        """
        Encode: c <-> (a OR b)
        """
        c = self.new_var(("union", a, b))

        # c → (a OR b)
        self.clauses.append([-c, a, b])

        # (a → c) and (b → c)
        self.clauses.append([c, -a])
        self.clauses.append([c, -b])

        return c

    def encode_intersection(self, a, b):
        """
        Encode: c <-> (a AND b)
        """
        c = self.new_var(("and", a, b))

        # c → a AND b
        self.clauses.append([-c, a])
        self.clauses.append([-c, b])

        # (a AND b) → c
        self.clauses.append([c, -a, -b])

        return c

    def encode_difference(self, a, b):
        """
        Encode: c <-> (a AND NOT b)
        """
        c = self.new_var(("diff", a, b))

        self.clauses.append([-c, a])
        self.clauses.append([-c, -b])

        return c

    def encode_join(self, a, b):
        """
        Approximate relational join (A . B)

        In full relational semantics:
            join involves existential quantification over intermediate elements

        Here we approximate using conjunction:
            c <-> (a AND b)

        This is sufficient for demonstrating composition behavior
        within a bounded scope.
        """
        c = self.new_var(("join", a, b))

        self.clauses.append([-c, a])
        self.clauses.append([-c, b])
        self.clauses.append([c, -a, -b])

        return c

    # ============================================================
    # Transitive Closure (Approximation)
    # ============================================================

    def encode_closure(self, expr):
        """
        Approximate transitive closure ^R using bounded expansion:

            ^R ≈ R ∪ (R.R) ∪ (R.R.R)

        This avoids recursion (which SAT cannot express) and instead
        expands reachable paths up to a fixed depth.

        Tradeoff:
            + Captures short paths
            - Not complete for arbitrary-length paths
        """
        base = self.encode_expr(expr)

        # First level: R
        result = base

        # Second level: R.R
        level2 = self.encode_join(base, base)
        result = self.encode_union(result, level2)

        # Third level: R.R.R
        level3 = self.encode_join(level2, base)
        result = self.encode_union(result, level3)

        return result

    # ============================================================
    # Relation Variable Generation
    # ============================================================

    def create_relation_vars(self, relations, atoms):
        """
        Create Boolean variables for all possible tuples of each relation.

        Example:
            Relation: contains: Dir -> File
            Atoms: Dir0, File0

            → create variable:
               ('rel', 'contains', 'Dir0', 'File0')

        Returns:
            dict mapping relation name -> list of (var_id, a, b)
        """
        rel_vars = {}

        for rel_name, left, right in relations:
            rel_vars[rel_name] = []

            for a in atoms[left]:
                for b in atoms[right]:
                    var = self.new_var(("rel", rel_name, a, b))
                    rel_vars[rel_name].append((var, a, b))

        return rel_vars

    # ============================================================
    # Expression Encoding Dispatcher
    # ============================================================

    def encode_expr(self, expr):
        """
        Recursively encode an AST expression into CNF variables.
        """

        # ------------------------------
        # Base Case: Variable / Signature
        # ------------------------------
        if expr.__class__.__name__ == "Var":
            vars_for_sig = []

            # Currently one atom per signature (bounded scope)
            for i in range(1):
                atom = f"{expr.name}{i}"
                var = self.new_var(("member", expr.name, atom))
                vars_for_sig.append(var)

            # If only one atom, return it directly
            if len(vars_for_sig) == 1:
                return vars_for_sig[0]

            # Otherwise OR them together (set is non-empty)
            result = vars_for_sig[0]
            for v in vars_for_sig[1:]:
                result = self.encode_union(result, v)

            return result

        # ------------------------------
        # Composite Expressions
        # ------------------------------

        elif expr.__class__.__name__ == "Union":
            return self.encode_union(
                self.encode_expr(expr.left),
                self.encode_expr(expr.right)
            )

        elif expr.__class__.__name__ == "Intersection":
            return self.encode_intersection(
                self.encode_expr(expr.left),
                self.encode_expr(expr.right)
            )

        elif expr.__class__.__name__ == "Difference":
            return self.encode_difference(
                self.encode_expr(expr.left),
                self.encode_expr(expr.right)
            )

        elif expr.__class__.__name__ == "Join":
            return self.encode_join(
                self.encode_expr(expr.left),
                self.encode_expr(expr.right)
            )

        elif expr.__class__.__name__ == "Closure":
            return self.encode_closure(expr.expr)

        else:
            raise NotImplementedError(f"{type(expr)} not yet supported")

    # ============================================================
    # Utilities
    # ============================================================

    def get_var_name(self, var_id):
        """
        Reverse lookup: integer SAT variable -> semantic meaning
        """
        for k, v in self.var_map.items():
            if v == var_id:
                return k
        return None

    def get_cnf(self):
        """
        Return full list of CNF clauses
        """
        return self.clauses
