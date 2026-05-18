from lark import Lark, Transformer
from alloy_ast.nodes import *

# Load grammar definition from file
with open("parser/grammar.lark") as f:
    grammar = f.read()

# Initialize Lark parser with the starting rule
parser = Lark(grammar, start="model")


class ASTTransformer(Transformer):
    """
    Transforms Lark parse trees into custom AST node objects.
    Each method corresponds to a rule in the grammar.
    """

    def model(self, items):
        """
        Top-level model: returns a list of statements (AST nodes)
        """
        return list(items)

    def statement(self, items):
        """
        Unwraps the 'statement' rule so only the inner node is returned.
        """
        return items[0]

    def field_list(self, items):
        """
        Converts a list of fields into a Python list.
        """
        return list(items)

    def sig_decl(self, items):
        """
        Parses a signature declaration:
        sig A {} or sig B extends A {}
        May optionally include fields.
        """
        name = str(items[0])
        parent = None
        fields = []

        # Check for inheritance (sig B extends A)
        idx = 1
        if len(items) > 1 and isinstance(items[1], str):
            parent = items[1]
            idx += 1

        # Remaining item (if present) is the field list
        if len(items) > idx:
            fields = items[idx]

        return Sig(name, parent, fields)

    def pred_decl(self, items):
        """
        Parses a predicate declaration.
        """
        name = str(items[0])
        body = items[1]
        return Predicate(name, body)

    def fact_block(self, items):
        """
        Parses a fact block (global constraint).
        """
        return Fact(items[0])

    # ===== Expression Handling =====

    def union(self, items):
        return Union(items[0], items[1])

    def intersection(self, items):
        return Intersection(items[0], items[1])

    def difference(self, items):
        return Difference(items[0], items[1])

    def join(self, items):
        return Join(items[0], items[1])

    def transpose(self, items):
        return Transpose(items[0])

    def closure(self, items):
        return Closure(items[0])

    def var(self, items):
        """
        Parses a variable (signature name or identifier).
        """
        return Var(str(items[0]))

    # ===== Relation / Field Parsing =====

    def field(self, items):
        """
        Parses a field declaration:
        name : A -> B
        Returns (field_name, (A, B))
        """
        name = str(items[0])
        rel = items[1]
        return (name, rel)

    def relation(self, items):
        """
        Parses a relation type:
        A -> B
        Returns tuple (A, B)
        """
        left = str(items[0])
        right = str(items[1])
        return (left, right)


def parse_model(text):
    """
    Entry point for parsing an Alloy model.

    Steps:
    1. Parse raw text into a Lark parse tree
    2. Transform the tree into a custom AST
    """
    tree = parser.parse(text)
    return ASTTransformer().transform(tree)
