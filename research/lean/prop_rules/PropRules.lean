/-
PropRules.lean (2026-11-26) — the prop-account rules as one small state machine, with the properties that must always hold PROVED.
Founder: "how can we add lean programming to test all of our math" → the single definition of the account rules that every
simulator (src/paper/payout_sim.hpp, research scripts) is compared against; `Main.lean` runs it over a list of daily results.

Scope: rule LOGIC only. It says nothing about whether the daily results fed in are right, nor about how the firm really applies a
rule — the plan numbers below are the ones read from support.lucidtrading.com on 2026-11-19 and pasted by the founder 2026-11-26.

All money is in CENTS (integers), measured from the account's starting balance: `bal = 0` is $50,000 on a 50K account.
One `step` = one trading day's closed result `u` (the daily loss limit is applied by whoever builds the day list).
Not modelled: intraday breach on open loss, the live-review pool after payout 5, account-count limits, fees.
-/
namespace PropRules

structure Plan where
  room      : Int   -- maximum loss: the breach line starts this far below the start
  lock      : Int   -- the breach line stops rising at start + lock
  target    : Int   -- evaluation profit target
  buffer    : Int   -- funded: nothing at or below start + buffer can be withdrawn
  minPay    : Int   -- smallest payout request
  minProfit : Int   -- smallest profit of a payout cycle
  consNum   : Int   -- consistency: best day × consDen ≤ consNum × cycle profit
  consDen   : Int
  cap1      : Int   -- cap of the first payout of a funded account
  capN      : Int   -- cap of every later payout

/-- What a plan must satisfy for the theorems below. -/
structure Plan.WF (p : Plan) : Prop where
  room_pos    : 0 < p.room
  lock_nonneg : 0 ≤ p.lock
  buffer_ge   : p.room + p.lock ≤ p.buffer
  minPay_pos  : 0 < p.minPay

/-- Lucid LucidPro 50K: target $3,000, max loss $2,000 end-of-day trailing and locking at $50,100, buffer $52,100, payout and
cycle profit at least $500, best day at most 40 % of the cycle's profit, caps $2,000 then $2,500. -/
def lucidPro50k : Plan :=
  { room := 200000, lock := 10000, target := 300000, buffer := 210000, minPay := 50000, minProfit := 50000,
    consNum := 40, consDen := 100, cap1 := 200000, capN := 250000 }

theorem lucidPro50k_wf : lucidPro50k.WF := by constructor <;> decide

inductive Stage where
  | eval | funded
  deriving DecidableEq, Repr

structure State where
  stage   : Stage
  bal     : Int   -- balance − start
  floor   : Int   -- breach line − start
  cyc     : Int   -- profit of the current payout cycle (funded)
  best    : Int   -- best day of the current cycle, 0 when no day was positive
  nPay    : Nat   -- payouts approved on this funded account
  earned  : Int   -- ledger: every daily result fed in so far
  paid    : Int   -- ledger: payouts taken out (before the profit split)
  dropped : Int   -- ledger: balances left behind in closed stages (failed / passed evaluations, breached accounts)

inductive Event where
  | none | evalFail | evalPass | breach
  | payout (amt : Int)
  deriving DecidableEq, Repr

def fresh (p : Plan) (st : Stage) (earned paid dropped : Int) : State :=
  { stage := st, bal := 0, floor := -p.room, cyc := 0, best := 0, nPay := 0,
    earned := earned, paid := paid, dropped := dropped }

def init (p : Plan) : State := fresh p .eval 0 0 0

/-- End-of-day trail: the line follows the balance up at `room` below it, never above start + lock, never down. -/
def newFloor (p : Plan) (floor bal : Int) : Int := max floor (min (bal - p.room) p.lock)

def cap (p : Plan) (n : Nat) : Int := if n = 0 then p.cap1 else p.capN

/-- One trading day. A failed evaluation or a breached funded account is replaced by a new evaluation the next day; a passed
evaluation becomes a funded account the next day. -/
def step (p : Plan) (s : State) (u : Int) : State × Event :=
  let bal := s.bal + u
  let earned := s.earned + u
  match s.stage with
  | .eval =>
    if bal ≤ s.floor then (fresh p .eval earned s.paid (s.dropped + bal), .evalFail)
    else if p.target ≤ bal then (fresh p .funded earned s.paid (s.dropped + bal), .evalPass)
    else ({ s with bal := bal, earned := earned, floor := newFloor p s.floor bal }, .none)
  | .funded =>
    if bal ≤ s.floor then (fresh p .eval earned s.paid (s.dropped + bal), .breach)
    else
      let floor := newFloor p s.floor bal
      let cyc := s.cyc + u
      let best := max s.best u
      let amt := min (cap p s.nPay) (bal - p.buffer)
      if p.buffer < bal ∧ p.minProfit ≤ cyc ∧ best * p.consDen ≤ p.consNum * cyc ∧ p.minPay ≤ amt then
        ({ s with bal := bal - amt, floor := floor, cyc := 0, best := 0, nPay := s.nPay + 1,
                  earned := earned, paid := s.paid + amt }, .payout amt)
      else
        ({ s with bal := bal, floor := floor, cyc := cyc, best := best, earned := earned }, .none)

/-- Run a list of daily results from a state. -/
def run (p : Plan) (s : State) (days : List Int) : State := days.foldl (fun s u => (step p s u).1) s

/-! ## What always holds -/

structure Inv (p : Plan) (s : State) : Prop where
  floor_le_lock : s.floor ≤ p.lock                       -- the breach line never passes start + lock
  floor_ge      : -p.room ≤ s.floor                      -- … and is never below its starting place
  alive         : s.floor < s.bal                        -- a live account is always above its breach line
  ledger        : s.earned = s.bal + s.paid + s.dropped  -- no money appears or disappears
  best_nonneg   : 0 ≤ s.best

theorem inv_init (p : Plan) (hp : p.WF) : Inv p (init p) := by
  obtain ⟨w1, w2, w3, w4⟩ := hp
  constructor <;> simp [init, fresh] <;> omega

theorem inv_step (p : Plan) (hp : p.WF) (s : State) (u : Int) (h : Inv p s) : Inv p (step p s u).1 := by
  obtain ⟨w1, w2, w3, w4⟩ := hp
  obtain ⟨h1, h2, h3, h4, h5⟩ := h
  unfold step
  cases hs : s.stage <;> simp only [] <;> (repeat' split) <;> constructor <;> simp only [fresh, newFloor] <;> omega

theorem inv_run (p : Plan) (hp : p.WF) (days : List Int) : ∀ s, Inv p s → Inv p (run p s days) := by
  induction days with
  | nil => intro s h; exact h
  | cons u t ih => intro s h; exact ih _ (inv_step p hp s u h)

/-- From a fresh evaluation, after ANY list of days: the ledger balances and the account is above its breach line. -/
theorem always (p : Plan) (hp : p.WF) (days : List Int) : Inv p (run p (init p) days) :=
  inv_run p hp days _ (inv_init p hp)

/-- The breach line never moves down while the same account lives (no reset that day). -/
theorem floor_mono (p : Plan) (s : State) (u : Int)
    (h : (step p s u).2 = .none ∨ ∃ a, (step p s u).2 = .payout a) : s.floor ≤ (step p s u).1.floor := by
  revert h
  unfold step
  cases hs : s.stage <;> simp only [] <;> (repeat' split) <;> simp [newFloor] <;> omega

/-- An account is closed (failed / breached) exactly when the day ends at or below the breach line. -/
theorem closed_iff (p : Plan) (s : State) (u : Int) :
    ((step p s u).2 = .evalFail ∨ (step p s u).2 = .breach) ↔ s.bal + u ≤ s.floor := by
  unfold step
  cases hs : s.stage <;> simp only [] <;> (repeat' split) <;> simp <;> omega

/-- Every approved payout obeys every rule, and cannot itself breach the account. -/
theorem payout_ok (p : Plan) (hp : p.WF) (s : State) (u a : Int) (h : Inv p s) (he : (step p s u).2 = .payout a) :
    s.stage = .funded
    ∧ p.minPay ≤ a ∧ a ≤ cap p s.nPay                                   -- size: at least the minimum, at most the cap
    ∧ p.minProfit ≤ s.cyc + u                                           -- the cycle made its minimum profit
    ∧ (max s.best u) * p.consDen ≤ p.consNum * (s.cyc + u)              -- consistency
    ∧ p.buffer ≤ (step p s u).1.bal                                     -- the buffer is never withdrawn
    ∧ (step p s u).1.floor = p.lock                                     -- the breach line is locked by then
    ∧ (step p s u).1.paid = s.paid + a ∧ (step p s u).1.cyc = 0 ∧ (step p s u).1.best = 0 := by   -- and the cycle resets
  obtain ⟨w1, w2, w3, w4⟩ := hp
  obtain ⟨h1, h2, h3, h4, h5⟩ := h
  revert he
  unfold step
  cases hs : s.stage <;> simp only [] <;> (repeat' split) <;> simp [newFloor] <;> intros <;> (try subst_vars) <;> (try simp_all) <;> omega

/-- Payouts only ever add up; nothing is clawed back. -/
theorem paid_mono (p : Plan) (hp : p.WF) (s : State) (u : Int) : s.paid ≤ (step p s u).1.paid := by
  obtain ⟨w1, w2, w3, w4⟩ := hp
  unfold step
  cases hs : s.stage <;> simp only [] <;> (repeat' split) <;> simp [fresh] <;> omega

end PropRules
