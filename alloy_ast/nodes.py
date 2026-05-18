# ============================================================
# Core AST Node Definitions
# ============================================================

class Sig:
    """
    Represents a signature (set) in the Alloy model.

    Example:
        sig Person {}
        sig Admin extends Person {}
    """
    def __init__(self, name, parent=None, fields=None):
        self.name = name
        self.parent = parent
        self.fields = fields or []   # list of (field_name, (A, B))


class Predicate:
    """
    Represents a predicate (named constraint block).
    """
    def __init__(self, name, body):
        self.name = name
        self.body = body


class Fact:
    """
    Represents a global fact (always enforced constraint).
    """
    def __init__(self, body):
        self.body = body


class Var:
    """
    Represents a variable or signature reference in an expression.
    """
    def __init__(self, name):
        self.name = name


# ============================================================
# Expression Nodes (Relational Operators)
# ============================================================

class Union:
    """Represents A + B"""
    def __init__(self, left, right):
        self.left = left
        self.right = right


class Intersection:
    """Represents A & B"""
    def __init__(self, left, right):
        self.left = left
        self.right = right


class Difference:
    """Represents A - B"""
    def __init__(self, left, right):
        self.left = left
        self.right = right


class Join:
    """Represents A . B (relational join)"""
    def __init__(self, left, right):
        self.left = left
        self.right = right


class Transpose:
    """Represents ~A (relation transpose)"""
    def __init__(self, expr):
        self.expr = expr


class Closure:
    """Represents ^A (transitive closure)"""
    def __init__(self, expr):
        self.expr = expr
