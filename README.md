<p align="center">
  <img src="./mdview-icon.png" alt="mdview icon" width="112">
</p>

<h1 align="center">mdview</h1>

<p align="center">
  Render Markdown files, pipes, and inline text in your terminal.
</p>

**mdview** is a Python command-line tool for reading Markdown on macOS and Linux. It renders GitHub-style tables, highlights language-tagged code blocks, and displays Unicode emoji and shortcodes like `:rocket:`. Links show their destinations while preserving formatting in the link text.

## Install from source

Requires Python 3.9 or later. From the repository root, run:

```sh
pipx install .
```

If you're already working in a Python virtual environment, you can use `python -m pip install .` instead. Both commands install the `mdview` executable.

## Usage

```sh
mdview README.md
git show HEAD:README.md | mdview
mdview -t '## Ready :rocket:'
mdview --width 72 --color never README.md
mdview --color always README.md | less -R
```

Use `mdview -` to read standard input explicitly. You can also omit the filename when piping or redirecting input. To paste Markdown at the terminal, run `mdview -`, paste the text, then press Ctrl+D on a new line.

## Options

| Option | Behavior |
| --- | --- |
| `FILE` | Read a UTF-8 Markdown file. Pass `-` for standard input. |
| `-t`, `--text MARKDOWN` | Render Markdown supplied as a command-line argument. |
| `--color auto` | Style output in a terminal and use plain output when piped or redirected. This is the default. |
| `--color always` | Keep ANSI styling when piping to a compatible pager such as `less -R`. |
| `--color never` | Produce plain output. |
| `--width COLUMNS` | Override the output width. The minimum is 20 columns. |
| `-h`, `--help` | Show the command-line help. |
