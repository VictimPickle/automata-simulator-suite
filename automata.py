"""DFA and DPDA simulation and analysis. Extracted from the published notebook.

Importing this module never starts an interactive demo.
"""

from collections import defaultdict, deque

from typing import Optional

class DFA:
    """
    DFA = (Q, Σ, δ, q0, F)
    """
    def __init__(self, states, alphabet, start, finals, transitions):
        self.states      = set(states)
        self.alphabet    = set(alphabet)
        self.start       = start
        self.finals      = set(finals)
        self.transitions = dict(transitions)
        self.dead_state  = None

def read_dfa() -> DFA:
    print("=== DFA Specification Input ===")
    states   = input("States (space-separated): ").split()
    alphabet = input("Alphabet (space-separated): ").split()
    start    = input("Start state: ").strip()
    finals   = input("Final states (space-separated): ").split()

    n_trans = int(input("Number of transitions: "))
    print("Transitions (format: from_state symbol to_state), one per line:")
    raw_transitions = []
    for _ in range(n_trans):
        parts = input().split()
        if len(parts) != 3:
            raise ValueError(f"Bad transition format: {parts}")
        raw_transitions.append(tuple(parts))

    n_strings = int(input("Number of test strings: "))
    print("Test strings (one per line, use λ or empty line for empty string):")
    test_strings = []
    for _ in range(n_strings):
        s = input().strip()
        if s in ("λ", "lambda", "ε"):
            s = ""
        test_strings.append(s)

    dfa = validate_dfa(states, alphabet, start, finals, raw_transitions)
    return dfa, test_strings

def validate_dfa(states, alphabet, start, finals, raw_transitions) -> DFA:
    states_set  = set(states)
    alpha_set   = set(alphabet)
    transitions = {}

    # ── Rule 1: start state ∈ Q
    if start not in states_set:
        raise ValueError(f"[VALIDATION ERROR] Start state '{start}' not in state set {states_set}")

    # ── Rule 2: F ⊆ Q
    for f in finals:
        if f not in states_set:
            raise ValueError(f"[VALIDATION ERROR] Final state '{f}' not in state set {states_set}")

    # ── Rule 3 & 4: transitions are valid; no duplicate (q,a)
    for (src, sym, dst) in raw_transitions:
        if src not in states_set:
            raise ValueError(f"[VALIDATION ERROR] Transition source '{src}' not in Q")
        if dst not in states_set:
            raise ValueError(f"[VALIDATION ERROR] Transition destination '{dst}' not in Q")
        if sym not in alpha_set:
            raise ValueError(f"[VALIDATION ERROR] Symbol '{sym}' not in alphabet Σ")
        key = (src, sym)
        if key in transitions:
            raise ValueError(
                f"[VALIDATION ERROR] Duplicate transition for ({src}, '{sym}') — "
                f"DFA allows at most one transition per (state, symbol) pair"
            )
        transitions[key] = dst

    dfa = DFA(states_set, alpha_set, start, finals, transitions)
    return dfa

def complete_dfa(dfa: DFA) -> None:
    dead = "DEAD"
    while dead in dfa.states:
        dead = dead + "_"

    needs_dead = False
    for q in list(dfa.states):
        for a in dfa.alphabet:
            if (q, a) not in dfa.transitions:
                dfa.transitions[(q, a)] = dead
                needs_dead = True

    if needs_dead:
        dfa.states.add(dead)
        for a in dfa.alphabet:
            dfa.transitions[(dead, a)] = dead
        dfa.dead_state = dead
        print(f"[INFO] DEAD state '{dead}' added for missing transitions.")
    else:
        print("[INFO] DFA is already complete — no DEAD state needed.")

def find_reachable(dfa: DFA) -> set:
    visited = {dfa.start}
    queue   = deque([dfa.start])
    while queue:
        q = queue.popleft()
        for a in dfa.alphabet:
            nxt = dfa.transitions.get((q, a))
            if nxt and nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return visited

def find_unreachable(dfa: DFA) -> set:
    return dfa.states - find_reachable(dfa)

def find_dead_states(dfa: DFA) -> set:
    reverse = defaultdict(set)
    for (src, sym), dst in dfa.transitions.items():
        reverse[dst].add(src)

    # BFS backward from final states
    can_reach_final = set(dfa.finals)
    queue = deque(dfa.finals)
    while queue:
        q = queue.popleft()
        for pred in reverse[q]:
            if pred not in can_reach_final:
                can_reach_final.add(pred)
                queue.append(pred)

    return dfa.states - can_reach_final

def is_language_finite(dfa: DFA) -> bool:
    reachable = find_reachable(dfa)
    dead      = find_dead_states(dfa)
    useful    = reachable - dead   # states on some accepting path

    # Build adjacency list restricted to 'useful'
    adj = defaultdict(set)
    for (src, sym), dst in dfa.transitions.items():
        if src in useful and dst in useful:
            adj[src].add(dst)

    # DFS cycle detection
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {q: WHITE for q in useful}

    def has_cycle(v):
        color[v] = GRAY
        for u in adj[v]:
            if color[u] == GRAY:
                return True   # back-edge → cycle
            if color[u] == WHITE and has_cycle(u):
                return True
        color[v] = BLACK
        return False

    for q in useful:
        if color[q] == WHITE:
            if has_cycle(q):
                return False   # infinite language

    return True

def run_dfa(dfa: DFA, string: str) -> dict:
    display = string if string else "λ (empty string)"
    current = dfa.start
    path    = [current]
    result  = {
        "string"      : display,
        "start"       : dfa.start,
        "path"        : path,
        "final_state" : None,
        "accepted"    : False,
        "early_stop"  : False,
        "invalid"     : False,
        "steps"       : []
    }

    for i, symbol in enumerate(string):
        if symbol not in dfa.alphabet:
            result["invalid"]     = True
            result["final_state"] = current
            result["steps"].append(
                f"  Step {i+1}: Symbol '{symbol}' ∉ Σ → INVALID INPUT"
            )
            return result

        nxt = dfa.transitions.get((current, symbol))

        step_str = f"  Step {i+1}: δ({current}, '{symbol}') = {nxt}"
        result["steps"].append(step_str)

        current = nxt
        path.append(current)
        if current == dfa.dead_state:
            result["early_stop"]  = True
            result["final_state"] = current
            result["steps"].append(
                f"  → Reached DEAD state. Rejecting early."
            )
            return result

    result["final_state"] = current
    result["accepted"]    = current in dfa.finals
    return result

def print_dfa_report(result: dict) -> None:
    print("\n" + "─" * 50)
    print(f"  Input String : {result['string']}")
    print(f"  Start State  : {result['start']}")

    if result["invalid"]:
        for s in result["steps"]:
            print(s)
        print(f"  Result       : ✗ INVALID (symbol not in alphabet)")
    else:
        print(f"  Path         : {' → '.join(result['path'])}")
        for s in result["steps"]:
            print(s)
        print(f"  Final State  : {result['final_state']}")
        if result["early_stop"]:
            print(f"  Result       : ✗ REJECTED (DEAD state reached early)")
        elif result["accepted"]:
            print(f"  Result       : ✓ ACCEPTED")
        else:
            print(f"  Result       : ✗ REJECTED")
    print("─" * 50)

def main_dfa():
    print("╔══════════════════════════════════╗")
    print("║        DFA SIMULATOR             ║")
    print("╚══════════════════════════════════╝\n")

    try:
        dfa, test_strings = read_dfa()
    except ValueError as e:
        print(str(e))
        return

    # Complete the DFA
    complete_dfa(dfa)

    # Analysis
    unreachable = find_unreachable(dfa)
    dead_states = find_dead_states(dfa)
    finite      = is_language_finite(dfa)

    print(f"\n[ANALYSIS]")
    print(f"  Unreachable states : {unreachable if unreachable else '∅'}")
    print(f"  Dead states        : {dead_states if dead_states else '∅'}")
    print(f"  Language is        : {'FINITE' if finite else 'INFINITE'}")

    # Execute test strings
    print("\n[EXECUTION]")
    for s in test_strings:
        result = run_dfa(dfa, s)
        print_dfa_report(result)

def demo_dfa():
    print("╔══════════════════════════════════╗")
    print("║     DFA DEMO (ends with '1')     ║")
    print("╚══════════════════════════════════╝\n")

    states   = ["q0", "q1"]
    alphabet = ["0", "1"]
    start    = "q0"
    finals   = ["q1"]
    raw_trans = [
        ("q0", "0", "q0"),
        ("q0", "1", "q1"),
        ("q1", "0", "q0"),
        ("q1", "1", "q1"),
    ]
    test_strings = ["1", "0", "101", "110", "000", "", "2", "1011"]

    dfa = validate_dfa(states, alphabet, start, finals, raw_trans)
    complete_dfa(dfa)

    unreachable = find_unreachable(dfa)
    dead_states = find_dead_states(dfa)
    finite      = is_language_finite(dfa)

    print(f"\n[ANALYSIS]")
    print(f"  Unreachable states : {unreachable if unreachable else '∅'}")
    print(f"  Dead states        : {dead_states if dead_states else '∅'}")
    print(f"  Language is        : {'FINITE' if finite else 'INFINITE'}")

    print("\n[EXECUTION]")
    for s in test_strings:
        result = run_dfa(dfa, s)
        print_dfa_report(result)

from typing import List, Tuple, Optional, Dict

class DPDA:
    LAMBDA = 'λ'

    def __init__(self, states, input_alpha, stack_alpha,
                 start, z0, finals, transitions):
        self.states       = set(states)
        self.input_alpha  = set(input_alpha)
        self.stack_alpha  = set(stack_alpha)
        self.start        = start
        self.z0           = z0
        self.finals       = set(finals)
        self.transitions  = dict(transitions)

def read_dpda() -> Tuple[DPDA, List[str]]:
    print("=== DPDA Specification Input ===")
    states      = input("States (space-separated): ").split()
    input_alpha = input("Input alphabet Σ (space-separated): ").split()
    stack_alpha = input("Stack alphabet Γ (space-separated): ").split()
    start       = input("Start state: ").strip()
    z0          = input("Initial stack symbol Z0: ").strip()
    finals      = input("Final states (space-separated): ").split()

    n_trans = int(input("Number of transitions: "))
    print("Transitions (format: from_state  input_sym_or_λ  stack_top  to_state  push_string_or_λ):")
    raw_transitions = []
    for _ in range(n_trans):
        parts = input().split()
        if len(parts) != 5:
            raise ValueError(f"Bad transition format: {parts}")
        raw_transitions.append(tuple(parts))

    n_strings = int(input("Number of test strings: "))
    test_strings = []
    for _ in range(n_strings):
        s = input().strip()
        if s in ("λ", "lambda", "ε", ""):
            s = ""
        test_strings.append(s)

    dpda = validate_dpda(states, input_alpha, stack_alpha,
                         start, z0, finals, raw_transitions)
    return dpda, test_strings

def validate_dpda(states, input_alpha, stack_alpha,
                  start, z0, finals, raw_trans) -> DPDA:
    """
    Validates DPDA specification and enforces the determinism condition.
    """
    S  = set(states)
    IA = set(input_alpha)
    SA = set(stack_alpha)

    if start not in S:
        raise ValueError(f"[VALIDATION ERROR] Start state '{start}' ∉ Q")
    if z0 not in SA:
        raise ValueError(f"[VALIDATION ERROR] Z0 '{z0}' ∉ Γ")
    for f in finals:
        if f not in S:
            raise ValueError(f"[VALIDATION ERROR] Final state '{f}' ∉ Q")

    transitions = {}
    for (src, sym, stk, dst, push) in raw_trans:
        if src not in S:
            raise ValueError(f"[VALIDATION ERROR] State '{src}' ∉ Q")
        if dst not in S:
            raise ValueError(f"[VALIDATION ERROR] State '{dst}' ∉ Q")
        if stk not in SA:
            raise ValueError(f"[VALIDATION ERROR] Stack symbol '{stk}' ∉ Γ")
        if sym != DPDA.LAMBDA and sym not in IA:
            raise ValueError(f"[VALIDATION ERROR] Input symbol '{sym}' ∉ Σ")
        push_actual = "" if push in (DPDA.LAMBDA, "ε") else push
        for c in push_actual:
            if c not in SA:
                raise ValueError(
                    f"[VALIDATION ERROR] Push symbol '{c}' ∉ Γ in transition {(src,sym,stk)}"
                )

        key = (src, sym, stk)
        if key in transitions:
            raise ValueError(
                f"[VALIDATION ERROR] Duplicate transition for {key} — violates determinism"
            )
        transitions[key] = (dst, push_actual)

    # ── Determinism: for each (q, X), cannot have both λ-move and a-move
    lambda_keys = {(q, X) for (q, a, X) in transitions if a == DPDA.LAMBDA}
    for (q, a, X) in transitions:
        if a != DPDA.LAMBDA and (q, X) in lambda_keys:
            raise ValueError(
                f"[VALIDATION ERROR] Determinism violated: "
                f"both δ({q}, λ, {X}) and δ({q}, '{a}', {X}) are defined"
            )

    return DPDA(S, IA, SA, start, z0, finals, transitions)

def run_dpda(dpda: DPDA, string: str,
             max_steps: int = 10_000) -> dict:
    
    display = string if string else "λ (empty string)"
    state   = dpda.start
    stack   = [dpda.z0]          # stack[-1] = top
    inp_pos = 0                  # position in input string
    steps   = []
    configs = [f"({state}, {repr(string[inp_pos:] if inp_pos<len(string) else 'λ')}, "
               f"{''.join(reversed(stack))})"]

    result = {
        "string"     : display,
        "start"      : dpda.start,
        "configs"    : configs,
        "steps"      : steps,
        "final_state": None,
        "accepted"   : False,
        "halted"     : False,
        "invalid"    : False,
    }

    step_count = 0

    while step_count < max_steps:
        step_count += 1

        # ── Check for out-of-alphabet symbol at current position
        if inp_pos < len(string) and string[inp_pos] not in dpda.input_alpha:
            result["invalid"] = True
            steps.append(
                f"  Step {step_count}: Symbol '{string[inp_pos]}' ∉ Σ → INVALID INPUT"
            )
            result["final_state"] = state
            return result

        # ── Stack empty: cannot continue
        if not stack:
            result["halted"]      = True
            result["final_state"] = state
            steps.append(f"  Step {step_count}: Stack empty — halted.")
            break

        stack_top = stack[-1]

        # ── Prefer λ-move (epsilon transition) if it exists
        lambda_key = (state, DPDA.LAMBDA, stack_top)
        input_sym  = string[inp_pos] if inp_pos < len(string) else None
        input_key  = (state, input_sym, stack_top) if input_sym else None

        if lambda_key in dpda.transitions:
            new_state, push_str = dpda.transitions[lambda_key]
            step_info = (
                f"  Step {step_count}: "
                f"δ({state}, λ, {stack_top}) = ({new_state}, "
                f"{'λ' if not push_str else push_str})"
                f"  [ε-move, stack: {''.join(reversed(stack))}]"
            )
            stack.pop()
            for ch in reversed(push_str):   # push so that push_str[0] is new top
                stack.append(ch)
            state = new_state

        elif input_key and input_key in dpda.transitions:
            new_state, push_str = dpda.transitions[input_key]
            step_info = (
                f"  Step {step_count}: "
                f"δ({state}, '{input_sym}', {stack_top}) = ({new_state}, "
                f"{'λ' if not push_str else push_str})"
                f"  [stack: {''.join(reversed(stack))}]"
            )
            stack.pop()
            for ch in reversed(push_str):
                stack.append(ch)
            state   = new_state
            inp_pos += 1

        else:
            # No applicable transition — DPDA halts
            result["halted"]      = True
            result["final_state"] = state
            steps.append(
                f"  Step {step_count}: No transition for "
                f"({state}, "
                f"{'λ' if inp_pos >= len(string) else repr(string[inp_pos])}, "
                f"{stack_top}) — halted."
            )
            break

        remaining = string[inp_pos:] if inp_pos < len(string) else "λ"
        stack_str = ''.join(reversed(stack)) if stack else "∅"
        steps.append(step_info)
        configs.append(f"({state}, {repr(remaining)}, {stack_str})")

        # ── Check acceptance after consuming all input
        if inp_pos == len(string):
            # Try remaining ε-moves before deciding
            # (handled in next iteration — only accept when truly stuck or done)
            if not stack:
                break
            next_stack_top = stack[-1]
            next_lambda = (state, DPDA.LAMBDA, next_stack_top)
            if next_lambda not in dpda.transitions:
                break   # no more ε-moves → finalize

    result["final_state"] = state
    result["accepted"]    = (inp_pos == len(string)) and (state in dpda.finals)
    return result

def print_dpda_report(result: dict) -> None:
    print("\n" + "─" * 60)
    print(f"  Input String   : {result['string']}")
    print(f"  Start State    : {result['start']}")

    if result["invalid"]:
        for s in result["steps"]:
            print(s)
        print(f"  Result         : ✗ INVALID (symbol not in Σ)")
    else:
        print(f"\n  Configuration trace:")
        for i, cfg in enumerate(result["configs"]):
            print(f"    C{i}: {cfg}")
        print(f"\n  Step-by-step:")
        for s in result["steps"]:
            print(s)
        print(f"\n  Final State    : {result['final_state']}")
        if result["accepted"]:
            print(f"  Result         : ✓ ACCEPTED (final state ∈ F, input consumed)")
        else:
            print(f"  Result         : ✗ REJECTED")
    print("─" * 60)

def demo_dpda():
    
    print("╔══════════════════════════════════════╗")
    print("║  DPDA DEMO: L = { aⁿbⁿ | n ≥ 1 }   ║")
    print("╚══════════════════════════════════════╝\n")

    DPDA.LAMBDA = 'λ'
    states      = ["q0", "q1", "q2"]
    input_alpha = ["a", "b"]
    stack_alpha = ["Z", "A"]
    start       = "q0"
    z0          = "Z"
    finals      = ["q2"]
    raw_trans = [
        ("q0", "a",  "Z", "q0", "AZ"),
        ("q0", "a",  "A", "q0", "AA"),
        ("q0", "b",  "A", "q1", "λ"),
        ("q1", "b",  "A", "q1", "λ"),
        ("q1", "λ",  "Z", "q2", "Z"),
    ]
    test_strings = ["ab", "aabb", "aaabbb", "aab", "abb", "abab", ""]

    dpda = validate_dpda(states, input_alpha, stack_alpha,
                         start, z0, finals, raw_trans)

    print(f"[INFO] DPDA validated successfully.")
    print(f"  Q  = {dpda.states}")
    print(f"  Σ  = {dpda.input_alpha}")
    print(f"  Γ  = {dpda.stack_alpha}")
    print(f"  q0 = {dpda.start}, Z0 = {dpda.z0}, F = {dpda.finals}")

    print("\n[EXECUTION]")
    for s in test_strings:
        result = run_dpda(dpda, s)
        print_dpda_report(result)

