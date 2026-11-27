#!/usr/bin/env python3
"""four_leg_page_book.py — research/preregistered/2026-11-24_four_leg_page_book.md. Research only. → out/four_leg_page_book.txt
flags + 10:00 momentum + cascade + gap retest vs the current prop book: survivors_book.py's own code with the book list replaced."""
ROOT = '/home/theone/Desktop/rithmic_engine'
src = open(f'{ROOT}/research/programs/survivors_book.py').read()
head, rest = src.split("sd0 = book2(CUR)[0].std()")
tail = rest[rest.index("PER = {'2010-19'"):].replace("survivors_book.txt", "four_leg_page_book.txt")
exec(head)
L[0] = 'four_leg_page_book.py — flags + 10:00 momentum + cascade + gap retest vs the current prop book (research/preregistered/2026-11-24_four_leg_page_book.md)'
sd0 = book2(CUR)[0].std(); best = None
for m in range(1, 7):
    sd = book2({'flags': 3, 'm10': m, 'casc': 3, 'gap_or_retest': m})[0].std()
    if best is None or abs(sd - sd0) < abs(best[1] - sd0): best = (m, sd)
m3 = best[0]; say(f'daily sd (frame S): CURRENT ${sd0:,.0f} · PAGE4 at m = {m3}: ${best[1]:,.0f}'); say()
BOOKS = {'CURRENT flags 3 / weak 1 / cascade 3': CUR, f'PAGE4 flags 3 / 10:00 {m3} / cascade 3 / gap retest {m3}': {'flags': 3, 'm10': m3, 'casc': 3, 'gap_or_retest': m3}}
KEY = list(BOOKS); SENS = {f'PAGE4 sensitivity 10:00 and gap retest = {m3 + dm}': {'flags': 3, 'm10': m3 + dm, 'casc': 3, 'gap_or_retest': m3 + dm} for dm in (-1, 1) if 1 <= m3 + dm <= 6}
exec(tail)
