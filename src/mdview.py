"""Render Markdown files and standard input in the terminal."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
from typing import TYPE_CHECKING, Iterable, Iterator, Optional, Sequence

from rich.console import Console
from rich.emoji import Emoji
from rich.markdown import Markdown

if TYPE_CHECKING:
    from markdown_it.token import Token


# Display terminal control characters as visible escapes. Keep whitespace
# used by the Markdown parser and by code blocks.
CONTROL_ESCAPES = {
    code: f"\\x{code:02x}"
    for code in (*range(0x20), *range(0x7F, 0xA0))
    if code not in (0x09, 0x0A, 0x0D)
}


class TerminalMarkdown(Markdown):
    inlines = Markdown.inlines | {"link"}


def prepare_tokens(tokens: Iterable[Token]) -> Iterator[Token]:
    link_url = ""
    for token in tokens:
        if token.content:
            token.content = token.content.translate(CONTROL_ESCAPES)
        if token.type == "text":
            token.content = Emoji.replace(token.content)
        if token.children:
            token.children = list(prepare_tokens(token.children))
        # Rich's plain-link renderer flattens labels to text, losing emphasis.
        # Keep the label's inline tokens and print the destination after them.
        if token.type == "link_open":
            link_url = str(token.attrs.get("href", "")).translate(CONTROL_ESCAPES)
            token = token.copy(type="span_open", tag="link")
        elif token.type == "link_close":
            yield token.copy(type="span_close", tag="link")
            yield token.copy(type="text", tag="", nesting=0, content=f" ({link_url})")
            continue
        yield token


def read_markdown(args: argparse.Namespace, parser: argparse.ArgumentParser) -> str:
    if args.text is not None:
        return args.text
    if args.path is None and sys.stdin.isatty():
        parser.error("provide a file, use --text, or use '-' to read from the terminal")
    if args.path is None or args.path == "-":
        return sys.stdin.buffer.read().decode("utf-8-sig")
    return Path(args.path).read_text(encoding="utf-8-sig")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mdview", description="Render Markdown in the terminal."
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("path", metavar="FILE", nargs="?", help="UTF-8 file or '-' for stdin")
    source.add_argument("-t", "--text", metavar="MARKDOWN", help="read Markdown from an argument")
    parser.add_argument(
        "--color",
        choices=("auto", "always", "never"),
        default="auto",
        help="when to emit ANSI styling (default: auto)",
    )
    parser.add_argument(
        "--width", type=int, metavar="COLUMNS", help="override the output width (minimum: 20)"
    )
    args = parser.parse_args(argv)
    if args.width is not None and args.width < 20:
        parser.error("--width must be at least 20")

    try:
        source_text = read_markdown(args, parser)
    except (OSError, UnicodeError) as error:
        print(f"{parser.prog}: {error}", file=sys.stderr)
        return 1

    if not source_text.strip():
        return 0
    source_text = source_text.replace("\r\n", "\n").replace("\r", "\n")
    document = TerminalMarkdown(source_text.translate(CONTROL_ESCAPES), hyperlinks=False)
    document.parsed = list(prepare_tokens(document.parsed))
    console = Console(
        width=args.width,
        force_terminal={"auto": None, "always": True, "never": False}[args.color],
        color_system="standard" if args.color == "always" else "auto",
        no_color=False if args.color == "always" else None,
    )
    try:
        console.print(document)
        sys.stdout.flush()
    except BrokenPipeError:
        # Keep interpreter shutdown from flushing the closed pipe a second time.
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
