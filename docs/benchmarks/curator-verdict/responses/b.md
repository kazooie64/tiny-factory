## Print desk notes

**N01 — Pointer: OK** (`desk.py:4`).
- Date hyphens are removed — **OK** (`desk.py:5`).
- The sequence is zero-padded to at least three characters — **OK** (`desk.py:6`).
- A slash separates the date and sequence — **OK** (`desk.py:7`).

**N02 — Pointer: OK** (`desk.py:10`).
- Proofs use draft stock — **OK** (`desk.py:11–12`).
- Final posters use heavy stock — **OK** (`desk.py:13–14`).
- Other final jobs use standard stock — **OK** (`desk.py:15`).

**N03 — Pointer: MOVED**. `preview_size()` starts at `desk.py:18`, not line 14.
- A nonpositive scale preserves the dimensions — **OK** (`desk.py:19–20`).
- Positive scaled widths have a minimum of one — **OK** (`desk.py:21`).
- Positive scaled heights have a minimum of one — **OK** (`desk.py:22`).

**N04 — Pointer: OK** (`desk.py:25`).
- A nonpositive copy count needs zero packs — **OK** (`desk.py:26–27`).
- For positive copies, a pack size below one is invalid — **OK** (`desk.py:28–29`).
- A partly filled final pack counts as a pack — **OK** (`desk.py:30`), which uses integer ceiling division.

**N05 — Pointer: OK** (`desk.py:33`).
- Urgent jobs take the rush lane, including color jobs — **OK** (`desk.py:34–35`).
- Other color jobs take the color lane — **OK** (`desk.py:36–37`).
- Other monochrome jobs take the mono lane — **OK** (`desk.py:38`).

**N06 — Pointer: OK** (`desk.py:41`).
- Widths below 300 have a base margin of eight — **OK** (`desk.py:42`).
- Width 300 has a base margin of twelve — **OK** (`desk.py:42`).
- Bleed adds three to the base margin — **OK** (`desk.py:43–45`).

**N07 — Pointer: OK** (`desk.py:48`).
- Leading and trailing whitespace is stripped — **OK** (`desk.py:49`).
- A nonpositive limit yields an empty label — **OK** (`desk.py:50–51`).
- A positive limit keeps the beginning of the cleaned label — **OK** (`desk.py:52`).

**N08 — Pointer: MOVED**. `render_sheet()` starts at `desk.py:55`, not line 51.
- A saved sheet of matching size supplies the returned sheet — **OK** (`desk.py:57–58`).
- Every call records one draw — **WRONG** (`desk.py:59–61`). A draw is recorded only when no matching saved sheet is used. Correction: “A call records a draw when it uses the request pixels.”
- Every call records one check — **OK** (`desk.py:62`).

**N09 — Pointer: OK** (`desk.py:66`).
- Coated work starts at twenty seconds — **OK** (`desk.py:67`).
- Uncoated work starts at twelve seconds — **OK** (`desk.py:67`).
- Every layer after the first adds four seconds — **OK** (`desk.py:68–69`).

**N10 — Pointer: OK** (`desk.py:72`).
- The bucket is serial modulo eight — **OK** (`desk.py:73`).
- Only the last two year characters are kept — **OK** (`desk.py:74`).
- A hyphen separates year and bucket — **OK** (`desk.py:75`).

**N11 — Pointer: OK** (`desk.py:78`).
- An offline device reports unknown — **OK** (`desk.py:79–80`).
- An online level below ten requests replacement — **OK** (`desk.py:81–82`).
- An online level of ten is ready — **OK** (`desk.py:83`).

**N12 — Pointer: OK** (`desk.py:86`).
- Pickup waives the fee — **OK** (`desk.py:87–88`).
- A delivery of fifty or more copies costs nineteen — **WRONG** (`desk.py:89–90`). The function returns `9`; correct the note to “costs nine.”
- A smaller delivery costs four — **OK** (`desk.py:90–91`).

**N13 — Pointer: OK** (`desk.py:94`).
- Fragile work uses rigid packaging — **OK** (`desk.py:95–96`).
- Other work wider than 420 uses a tube — **OK** (`desk.py:97–98`).
- Other work exactly 420 wide ships flat — **OK** (`desk.py:99`).

**N14 — Pointer: MOVED**. `hold_hours()` starts at `desk.py:102`, not line 98.
- Members start with a 48-hour hold — **OK** (`desk.py:103`).
- Other customers start with a 24-hour hold — **OK** (`desk.py:103`).
- A holiday adds twelve hours — **OK** (`desk.py:104–106`).

**N15 — Pointer: OK** (`desk.py:109`).
- The item sequence is copied — **OK** (`desk.py:110`).
- A requested count line follows the items — **OK** (`desk.py:111–112`).
- That line reports the number of original items — **OK** (`desk.py:112`): it uses `len(items)`.
