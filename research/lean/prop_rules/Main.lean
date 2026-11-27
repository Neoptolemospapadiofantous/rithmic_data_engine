/-
Main.lean — runs the proved rules of PropRules.lean over daily results, for comparison with the other simulators.
stdin: one integer per line = a trading day's closed result in CENTS. args: [minProfitCents] (default: the plan's).
stdout: one line per day that has an event: `<day index from 0> <event> <amount cents> <balance after> <breach line after>`,
then `END <stage> <bal> <floor> <earned> <paid> <dropped>`.
-/
import PropRules
open PropRules

def evName : Event → String × Int
  | .none => ("none", 0) | .evalFail => ("evalFail", 0) | .evalPass => ("evalPass", 0) | .breach => ("breach", 0)
  | .payout a => ("payout", a)

partial def loop (p : Plan) (h : IO.FS.Stream) (out : IO.FS.Stream) (s : State) (i : Nat) : IO State := do
  let line ← h.getLine
  if line.isEmpty then return s
  match line.trimAscii.toString.toInt? with
  | none => loop p h out s i
  | some u =>
    let (s', e) := step p s u
    if e != .none then
      let (n, a) := evName e
      out.putStrLn s!"{i} {n} {a} {s'.bal} {s'.floor}"
    loop p h out s' (i + 1)

def main (args : List String) : IO Unit := do
  let p := match args.head? >>= String.toInt? with
    | some m => { lucidPro50k with minProfit := m }
    | none => lucidPro50k
  let s ← loop p (← IO.getStdin) (← IO.getStdout) (init p) 0
  let st := match s.stage with | .eval => "eval" | .funded => "funded"
  IO.println s!"END {st} {s.bal} {s.floor} {s.earned} {s.paid} {s.dropped}"
