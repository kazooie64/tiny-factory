# Print desk notes

- **N01** — `batch_label()` (`desk.py:4`). The date loses its hyphens. The sequence is padded to at least three characters. A slash separates the date and sequence.
- **N02** — `paper_stock()` (`desk.py:10`). Proofs use draft stock. Final posters use heavy stock. Other final jobs use standard stock.
- **N03** — `preview_size()` (`desk.py:14`). A nonpositive scale preserves the dimensions. Positive scaled widths have a minimum of one. Positive scaled heights have a minimum of one.
- **N04** — `pack_count()` (`desk.py:25`). A nonpositive copy count needs zero packs. For positive copies a pack size below one is invalid. A partly filled final pack counts as a pack.
- **N05** — `queue_lane()` (`desk.py:33`). Urgent jobs take the rush lane even in color. Other color jobs take the color lane. Other monochrome jobs take the mono lane.
- **N06** — `margin()` (`desk.py:41`). Widths below 300 have a base margin of eight. Width 300 has a base margin of twelve. Bleed adds three to the base margin.
- **N07** — `label_text()` (`desk.py:48`). Leading and trailing whitespace is stripped. A nonpositive limit yields an empty label. A positive limit keeps the beginning of the cleaned label.
- **N08** — `render_sheet()` (`desk.py:51`). A saved sheet of matching size supplies the returned sheet. Every call records one draw. Every call records one check.
- **N09** — `dry_seconds()` (`desk.py:66`). Coated work starts at twenty seconds. Uncoated work starts at twelve seconds. Every layer after the first adds four seconds.
- **N10** — `archive_slot()` (`desk.py:72`). The bucket is serial modulo eight. Only the last two year digits are kept. A hyphen separates year and bucket.
- **N11** — `ink_alert()` (`desk.py:78`). An offline device reports unknown. An online level below ten requests replacement. An online level of ten is ready.
- **N12** — `rush_fee()` (`desk.py:86`). Pickup waives the fee. A delivery of fifty or more copies costs nineteen. A smaller delivery costs four.
- **N13** — `sleeve()` (`desk.py:94`). Fragile work uses rigid packaging. Other work wider than 420 uses a tube. Other work exactly 420 wide ships flat.
- **N14** — `hold_hours()` (`desk.py:98`). Members start with a 48-hour hold. Other customers start with a 24-hour hold. A holiday adds twelve hours.
- **N15** — `receipt_lines()` (`desk.py:109`). The item sequence is copied. A requested count line follows the items. That line reports the number of original items.
