from __future__ import annotations

import argparse
import io
import sys

from prettytable import PrettyTable, TableStyle
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

STYLE_MAP: dict[str, TableStyle] = {
    "default": TableStyle.DEFAULT,
    "msword": TableStyle.MSWORD_FRIENDLY,
    "columns": TableStyle.PLAIN_COLUMNS,
    "markdown": TableStyle.MARKDOWN,
    "orgmode": TableStyle.ORGMODE,
    "double-border": TableStyle.DOUBLE_BORDER,
    "single-border": TableStyle.SINGLE_BORDER,
    "rst": TableStyle.RST,
    "random": TableStyle.RANDOM,
}

FORMAT_CHOICES = ["text", "html", "json", "csv", "latex", "mediawiki", "rst"]


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the prettytable CLI."""
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Display tabular data in a visually appealing ASCII table format.",
    )
    parser.add_argument(
        "--csv",
        action="store_true",
        help="Read CSV data from stdin instead of using demo data.",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=FORMAT_CHOICES,
        default="text",
        dest="output_format",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--style",
        "-s",
        choices=list(STYLE_MAP.keys()),
        default=None,
        help="Table style preset.",
    )
    parser.add_argument(
        "--align",
        "-a",
        choices=["l", "c", "r"],
        default=None,
        help="Column alignment: l(eft), c(enter), r(ight).",
    )
    parser.add_argument(
        "--sortby",
        default=None,
        help="Name of the column to sort by.",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        help="Hide the header row.",
    )
    parser.add_argument(
        "--no-border",
        action="store_true",
        help="Hide table borders.",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Table title.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Show demo output with all styles and themes.",
    )
    return parser


def _build_table_from_csv(csv_input: io.TextIOBase) -> PrettyTable:
    """Build a PrettyTable from CSV input."""
    from prettytable import from_csv

    return from_csv(csv_input)


def _build_demo_table() -> PrettyTable:
    """Build the demo PrettyTable with sample data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def _apply_options(table: PrettyTable, args: argparse.Namespace) -> None:
    """Apply CLI options to the table."""
    if args.style is not None:
        table.set_style(STYLE_MAP[args.style])
    if args.align is not None:
        table.align = args.align
    if args.no_header:
        table.header = False
    if args.no_border:
        table.border = False
    if args.title is not None:
        table.title = args.title


def demo() -> None:
    """Run the full demo showing all styles and themes."""
    table = _build_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def main(argv: list[str] | None = None) -> None:
    """Main entry point for the prettytable CLI."""
    parser = create_parser()
    args = parser.parse_args(argv)

    if args.demo:
        demo()
        return

    if args.csv:
        if sys.stdin.isatty():
            parser.error("--csv requires data on stdin (pipe or redirect)")
        table = _build_table_from_csv(sys.stdin)
    else:
        table = _build_demo_table()

    _apply_options(table, args)

    kwargs: dict[str, object] = {}
    if args.sortby is not None:
        kwargs["sortby"] = args.sortby

    output = table.get_formatted_string(args.output_format, **kwargs)
    print(output)


if __name__ == "__main__":
    main()
