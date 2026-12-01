"""Print-house operations used by the job desk."""


def batch_label(day, sequence):
    prefix = day.replace("-", "")
    suffix = str(sequence).zfill(3)
    return f"{prefix}/{suffix}"


def paper_stock(kind, proof):
    if proof:
        return "draft"
    if kind == "poster":
        return "heavy"
    return "standard"


def preview_size(width, height, scale):
    if scale <= 0:
        return (width, height)
    return (max(1, int(width * scale)),
            max(1, int(height * scale)))


def pack_count(copies, sheets_per_pack):
    if copies <= 0:
        return 0
    if sheets_per_pack < 1:
        raise ValueError("pack size")
    return (copies + sheets_per_pack - 1) // sheets_per_pack


def queue_lane(urgent, color):
    if urgent:
        return "rush"
    if color:
        return "color"
    return "mono"


def margin(page_width, bleed):
    base = 8 if page_width < 300 else 12
    if bleed:
        return base + 3
    return base


def label_text(text, limit):
    clean = text.strip()
    if limit <= 0:
        return ""
    return clean[:limit]


def render_sheet(request, saved):
    counts = {"draws": 0, "checks": 0}
    if saved is not None and saved["size"] == request["size"]:
        sheet = saved["sheet"]
    else:
        sheet = request["pixels"]
        counts["draws"] += 1
    counts["checks"] += 1
    return sheet, counts


def dry_seconds(coated, layers):
    base = 20 if coated else 12
    extra = max(0, layers - 1) * 4
    return base + extra


def archive_slot(year, serial):
    bucket = serial % 8
    year_part = str(year)[-2:]
    return f"{year_part}-{bucket}"


def ink_alert(level, offline):
    if offline:
        return "unknown"
    if level < 10:
        return "replace"
    return "ready"


def rush_fee(copies, pickup):
    if pickup:
        return 0
    if copies >= 50:
        return 9
    return 4


def sleeve(width, fragile):
    if fragile:
        return "rigid"
    if width > 420:
        return "tube"
    return "flat"


def hold_hours(member, holiday):
    hours = 48 if member else 24
    if holiday:
        hours += 12
    return hours


def receipt_lines(items, show_total):
    lines = list(items)
    if show_total:
        lines.append(f"count={len(items)}")
    return lines
