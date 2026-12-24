# mytool

One sentence: what it does and for whom.

## Install

Linux, Python 3.11 or later, no dependencies.

```sh
git clone <repository url> mytool
ln -s "$PWD/mytool/mytool" ~/.local/bin/mytool
mytool install
mytool doctor
```

## Use

`mytool --help` lists every verb.

## Configuration

`~/.config/mytool/config.toml`, or `config.toml` in the folder `MYTOOL_HOME`, or the file named by `MYTOOL_CONFIG`.

## Scope

Owns: ... Leaves to others: ...

## Data sources

| Data | Source | How | Why not an official API |
|---|---|---|---|

## Works with

Nothing yet. Each line reads "works with X if present; without it, ...".

## Tests

```sh
python3 -m unittest discover -s tests
```

## Limits

## License

MIT
