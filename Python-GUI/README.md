# Python-GUI

A standard-library Tkinter GUI and source inventory for Python code found in the default branches of repositories accessible to the connected GitHub account.

## Run

```bash
python3.14 main.py
```

Tkinter must be installed with the interpreter. The GUI browses the inventory and opens source repositories; it does not execute arbitrary repository code.

## Inventory status

The inventory was generated from recursive Git trees on 2026-12-05. It counts `.py` files and common dependency/build metadata files in 17 accessible repositories. See `sources.json`.

This is not yet a source-code mirror or a Python 3.14 port. Many repositories have independent dependencies, entry points, native extensions, or runtime assumptions. Source collection and compatibility conversion must preserve project boundaries and be validated per project. The catalog should be refreshed before relying on it as exhaustive.

## Compatibility policy

The GUI itself targets Python >=3.14 and uses only the standard library. No compatibility claim is made for the inventoried projects until each is ported and tested.
