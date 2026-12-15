"""Explore DFA and DPDA execution with Tk. Run with python studio.py."""
import tkinter as tk
from tkinter import ttk

from automata import run_dfa, run_dpda, validate_dfa, validate_dpda


def binary_trace(word):
    machine = validate_dfa(
        ["even", "odd"], ["0", "1"], "even", ["even"],
        [("even", "0", "even"), ("even", "1", "odd"),
         ("odd", "0", "odd"), ("odd", "1", "even")],
    )
    result = run_dfa(machine, word)
    rows = [(0, "Start", "even")]
    for index, state in enumerate(result["path"][1:], 1):
        rows.append((index, word[index - 1], state))
    if result["invalid"]:
        rows.append((len(rows), "Invalid: " + repr(word[len(rows) - 1]), result["final_state"]))
    return result, rows


def stack_trace(word):
    machine = validate_dpda(
        ["push", "pop", "done"], ["a", "b"], ["Z", "A"], "push", "Z", ["done"],
        [("push", "a", "Z", "push", "AZ"), ("push", "a", "A", "push", "AA"),
         ("push", "b", "A", "pop", "λ"), ("pop", "b", "A", "pop", "λ"),
         ("pop", "λ", "Z", "done", "Z")],
    )
    result = run_dpda(machine, word)
    configs = result["configs"]
    rows = [(0, "Start", configs[0])]
    for index, step in enumerate(result["steps"], 1):
        rows.append((index, step.strip().partition(": ")[2], configs[min(index, len(configs) - 1)]))
    return result, rows


EXAMPLES = {
    "DFA   /   Binary parity": (
        "Accepts binary words with an even number of ones, including the empty word.",
        "1010", binary_trace, "State"),
    "DPDA   /   Matching counts": (
        "Accepts one or more a's followed by the same number of b's. λ consumes no input.",
        "aaabbb", stack_trace, "(state, unread input, stack top first)"),
}


class Studio(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=20)
        self.pack(fill="both", expand=True)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(6, weight=1)
        ttk.Label(self, text="Automata Studio", font=("Segoe UI", 24, "bold"),
                  foreground="#154f57").grid(row=0, sticky="w")
        self.machine = ttk.Combobox(self, values=list(EXAMPLES), state="readonly")
        self.machine.grid(row=1, sticky="ew", pady=(14, 4))
        self.machine.current(0)
        self.machine.bind("<<ComboboxSelected>>", self.load_example)
        self.description = ttk.Label(self, wraplength=560)
        self.description.grid(row=2, sticky="w", pady=(0, 12))
        controls = ttk.Frame(self)
        controls.grid(row=3, sticky="ew")
        controls.columnconfigure(1, weight=1)
        ttk.Label(controls, text="Input word").grid(row=0, column=0, padx=(0, 8))
        self.word = ttk.Entry(controls, font=("Consolas", 12))
        self.word.grid(row=0, column=1, sticky="ew")
        self.word.bind("<Return>", self.run)
        ttk.Button(controls, text="Run trace", command=self.run).grid(row=0, column=2, padx=(8, 0))
        self.verdict = ttk.Label(self, font=("Segoe UI", 14, "bold"))
        self.verdict.grid(row=4, sticky="w", pady=(14, 8))
        self.trace = ttk.Treeview(self, columns=("step", "move", "config"), show="headings")
        for key, title, width in [("step", "#", 48), ("move", "Transition", 310),
                                  ("config", "State", 260)]:
            self.trace.heading(key, text=title, anchor="w")
            self.trace.column(key, width=width, stretch=key != "step")
        self.trace.tag_configure("stripe", background="#eaf4f2")
        self.trace.grid(row=6, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(self, command=self.trace.yview)
        scroll.grid(row=6, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.trace.xview)
        horizontal.grid(row=7, sticky="ew")
        self.trace.configure(yscrollcommand=scroll.set, xscrollcommand=horizontal.set)
        self.load_example()

    def load_example(self, event=None):
        description, sample, _, heading = EXAMPLES[self.machine.get()]
        self.description.configure(text=description)
        self.word.delete(0, "end")
        self.word.insert(0, sample)
        self.trace.heading("config", text=heading)
        self.run()

    def run(self, event=None):
        word = self.word.get()
        self.trace.delete(*self.trace.get_children())
        if len(word) > 160:
            self.verdict.configure(text="Use up to 160 symbols per trace", foreground="#965124")
            return
        result, rows = EXAMPLES[self.machine.get()][2](word)
        verdict = "Invalid input" if result["invalid"] else "Accepted" if result["accepted"] else "Rejected"
        self.verdict.configure(text=f"{verdict}   ·   {word or 'λ'}",
                               foreground="#13665c" if result["accepted"] else "#965124",
                               wraplength=560)
        for row in rows:
            self.trace.insert("", "end", values=row, tags=("stripe",) if row[0] % 2 else ())


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Automata Studio")
    window.geometry("820x560")
    Studio(window)
    window.mainloop()
