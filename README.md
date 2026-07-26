# DFA and DPDA Simulators

A Python/Jupyter Notebook implementation of deterministic finite automata (**DFA**) and deterministic pushdown automata (**DPDA**) for the third practical assignment of the **Introduction to Theory of Computation** course.

## Project Overview

This project provides two step-by-step automata simulators:

- A **DFA simulator** with machine validation, automatic completion, state analysis, and input-string execution.
- A **DPDA simulator** with stack operations, determinism validation, lambda transitions, and configurable acceptance conditions.

The implementation is written in Python and organized in a Jupyter Notebook for easier execution, demonstration, and presentation.

## Features

### DFA Simulator

- Reads the set of states, alphabet, start state, final states, transitions, and test strings.
- Validates all states, symbols, and transitions.
- Rejects duplicate transitions for the same `(state, symbol)` pair.
- Automatically adds a `DEAD` state when transitions are missing.
- Finds reachable and unreachable states.
- Detects dead states that cannot reach any final state.
- Checks whether the accepted language is empty.
- Checks whether the accepted language is finite or infinite.
- Displays the execution path for every input string.
- Detects symbols outside the input alphabet.
- Stops early when the machine enters the automatically added dead state.

### DPDA Simulator

- Reads states, input alphabet, stack alphabet, start state, initial stack symbol, final states, transitions, and test strings.
- Validates input symbols, stack symbols, states, and transition definitions.
- Detects duplicate DPDA transitions.
- Enforces determinism by preventing both a lambda transition and an input-consuming transition for the same `(state, stack top)` pair.
- Supports lambda transitions using `λ`, `ε`, `eps`, `epsilon`, or `lambda`.
- Performs and displays stack pop/push operations step by step.
- Displays the complete configuration trace of the machine.
- Supports acceptance by final state and acceptance by empty stack.
- Uses a maximum-step limit to prevent infinite lambda-transition loops.

## Project Structure

```text
.
├── Project.ipynb
├── CT-HW3-MobinGhorbani610302175.pdf
└── README.md
```

- `Project.ipynb`: Main implementation and demonstration of the DFA and DPDA simulators.
- `CT-HW3-MobinGhorbani610302175.pdf`: Assignment report and analytical answers.
- `README.md`: Project documentation.

## Requirements

- Python 3.9 or newer
- Jupyter Notebook or JupyterLab

The simulator itself uses only Python standard-library modules such as:

- `collections`
- `typing`

## Running the Project

### Using Jupyter Notebook

Install Jupyter Notebook if it is not already installed:

```bash
python -m pip install notebook
```

Open the project directory and run:

```bash
jupyter notebook Project.ipynb
```

Then execute the notebook cells in order.

### Using Google Colab

1. Open Google Colab.
2. Select **File > Upload notebook**.
3. Upload `Project.ipynb`.
4. Run the cells in order.

## DFA Demonstration

The included DFA demonstration recognizes binary strings that end in `1`.

Example test strings include:

```text
1
0
101
110
000
λ
2
1011
```

For each input, the simulator reports:

- Start state
- State-transition path
- Individual transition steps
- Final state
- Accepted, rejected, or invalid result

## DPDA Demonstration

The included DPDA demonstration recognizes the language:

```text
L = { aⁿbⁿ | n ≥ 1 }
```

The stack stores one `A` symbol for every input `a`. When the machine begins reading `b` symbols, it removes one `A` for each `b`. A string is accepted only when the numbers and order of the symbols satisfy the language definition and the selected acceptance condition.

Example test strings include:

```text
ab
aabb
aaabbb
aab
abb
abab
λ
```

## Main Algorithms

### Reachability Analysis

The DFA simulator uses breadth-first search from the start state. States that are not visited are reported as unreachable.

### Dead-State Detection

The transition graph is reversed, and a backward breadth-first search begins from all final states. Any state that cannot reach a final state is classified as dead.

### Empty-Language Detection

The DFA language is empty when no final state is reachable from the start state.

### Finite-Language Detection

The simulator keeps only states that are both reachable and capable of reaching a final state. If this useful subgraph contains a cycle, the language is infinite; otherwise, it is finite.

### DPDA Stack Management

The Python list represents the stack, with `stack[-1]` as the top. During each transition, the current top symbol is removed and the replacement string is pushed in reverse order so that its first character becomes the new stack top.

## Complexity

For an input string of length `n`:

- DFA execution takes `O(n)` time.
- DPDA execution is generally linear in the number of executed transitions, subject to the configured maximum-step limit.
- DFA reachability and dead-state analysis take `O(|Q| + |δ|)` time.

## Author

**Mobin Ghorbani**  
Student ID: `610302175`  
GitHub: `victimpickle`

## Academic Use

This repository was created as an educational assignment for the Introduction to Theory of Computation course. It is intended to demonstrate automata simulation, validation, graph analysis, and stack-based computation.
