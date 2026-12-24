"""
utils.py — Shared display helpers for Academic Progress Analyzer.

Provides a simple table printer and styled console output helpers
without requiring any external libraries.
"""

# ── ANSI colour codes (work on most modern terminals) ────────────────────────
_GREEN  = "\033[92m"
_RED    = "\033[91m"
_CYAN   = "\033[96m"
_YELLOW = "\033[93m"
_BOLD   = "\033[1m"
_RESET  = "\033[0m"


def print_section(title: str):
    """Print a styled section header."""
    bar = "─" * (len(title) + 4)
    print(f"\n{_BOLD}{_CYAN}┌{bar}┐{_RESET}")
    print(f"{_BOLD}{_CYAN}│  {title}  │{_RESET}")
    print(f"{_BOLD}{_CYAN}└{bar}┘{_RESET}")


def print_success(msg: str):
    print(f"\n{_GREEN}  ✔  {msg}{_RESET}")


def print_error(msg: str):
    print(f"\n{_RED}  ✘  {msg}{_RESET}")


def print_info(msg: str):
    print(f"\n{_YELLOW}  ℹ  {msg}{_RESET}")


def print_table(headers: list, rows: list, col_width: int = 25):
    """
    Print a nicely formatted ASCII table.

    Args:
        headers   : List of column header strings.
        rows      : List of tuples (one per row).
        col_width : Default column width; auto-fit to content when possible.
    """
    if not rows:
        print_info("No data to display.")
        return

    # Compute column widths dynamically
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if i < len(widths):
                widths[i] = min(col_width, max(widths[i], len(str(cell) if cell is not None else "None")))

    def fmt_row(values):
        cells = []
        for i, v in enumerate(values):
            w = widths[i] if i < len(widths) else col_width
            text = str(v) if v is not None else "—"
            if len(text) > w:
                text = text[: w - 1] + "…"
            cells.append(text.ljust(w))
        return "  " + "  │  ".join(cells)

    separator = "  " + "──┼──".join("─" * w for w in widths)

    print()
    print(f"{_BOLD}{fmt_row(headers)}{_RESET}")
    print(separator)
    for row in rows:
        print(fmt_row(row))
    print()
