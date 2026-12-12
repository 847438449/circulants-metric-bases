"""Independently replay the SMT-LIB queries using cvc5.
For the more expensive searches, split both free position variables modulo
three. Substitutions v = 3*v1 + i for i=0,1,2 cover all integers.
"""
from itertools import product
from pathlib import Path
import cvc5

def run(data):
    solver = cvc5.Solver()
    solver.setOption("incremental", "false")
    ip = cvc5.InputParser(solver)
    ip.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, data, "query")
    sm = ip.getSymbolManager()
    answers = []
    while True:
        cmd = ip.nextCommand()
        if cmd.isNull():
            break
        result = cmd.invoke(solver,sm).strip()
        if result:
            answers.append(result)
    if answers != ["unsat"]:
        raise RuntimeError(answers)

def main():
    print("cvc5",cvc5.__version__)
    count = 0
    for kind, variables in [("domain",""), ("sufficient","xy"), ("necessary","ac")]:
        for r in range(6):
            path = Path("smt") / f"{kind}_{r}.smt2"
            raw = path.read_text()
            for residues in product(range(3),repeat=len(variables)):
                query = raw
                for var, offset in zip(variables, residues):
                    decl = f"(declare-fun {var} () Int)"
                    if query.count(decl) != 1 or var+"1 " in query:
                        raise ValueError((path,var))
                    sub = (f"(declare-fun {var}1 () Int)\n"
                           f"(define-fun {var} () Int (+ (* 3 {var}1) {offset}))")
                    query = query.replace(decl,sub)
                run(query)
                count += 1
            print(path.stem, 3**len(variables), "UNSAT",flush=True)
    print(f"PASS: {count} unsatisfiable subqueries covering all 18 original queries.")

if __name__=="__main__":
    main()
