## **Project Overview**

This project implements a lightweight Alloy-style relational logic engine in Python. It parses a subset of Alloy (`.als`) models, translates relational expressions into Boolean logic (CNF), and solves them using MiniSAT via the PySAT library.

The system then interprets the SAT solution and outputs a readable instance in Alloy-style format.

***

## **Project Structure**

    PROJECT/
    │
    ├── alloy_ast/
    ├── parser/
    │   ├── grammar.lark
    │   └── parser.py
    │
    ├── translator/
    │   └── cnf.py
    │
    ├── solver/
    │   └── minisat.py
    │
    ├── tests/
    │   ├── address_book.als
    │   ├── file_system.als
    │   ├── dag.als
    │   └── debug.als
    │
    ├── main.py
    └── README.txt

***

## **Requirements**

Install the required Python packages:

    pip install lark
    pip install python-sat

***

## **How to Run the Program**

1.  Open a terminal in the project directory
2.  Activate your virtual environment (if used)
3.  Run:

<!---->

    python main.py

***

## **How to Change the Target `.als` File**

Inside `main.py`, locate the following line near the top of the `main()` function:

```python
with open("tests/address_book.als") as f:
```

To run a different model, simply change the filename:

### Example:

```python
with open("tests/file_system.als") as f:
```

or:

```python
with open("tests/dag.als") as f:
```

or:

```python
with open("tests/debug.als") as f:
```

***

## **Supported Alloy Features**

The engine supports a subset of Alloy:

### ✅ Signatures

    sig A {}
    sig B extends A {}

### ✅ Relations (Fields)

    sig Dir {
        contains: Dir -> File
    }

### ✅ Predicates

    pred show { A + B }

### ✅ Relational Operators

*   Union: `+`
*   Intersection: `&`
*   Difference: `-`
*   Join: `.`
*   Transpose: `~`
*   Transitive Closure: `^`

***

## **Output Format**

The program outputs instances in Alloy-style:

    SAT: Found instance

    Instance:
      Person = {Person0}
      Address = {}
      addr = {(Person0, Address0)}

***

## **Test Files**

### `address_book.als`

*   Demonstrates signatures and relations

### `file_system.als`

*   Demonstrates relation usage and join

### `dag.als`

*   Demonstrates transitive closure (`^`)

### `debug.als`

*   Used for testing combinations of operators

***

## **Limitations**

*   Fixed scope (one atom per signature)
*   No strict type enforcement between relations and sets
*   Transitive closure is approximated (bounded expansion)
*   Multiplicity constraints (`one`, `some`, `lone`) are not implemented

***

## **Notes**

*   The SAT solver may produce different valid instances on each run
*   Some outputs may appear logically inconsistent due to simplified constraints
*   These limitations are expected given the scope of the project

***

## **Author**

Zachary Johnsen  
CSCI 372 — Comparative Programming Languages

***