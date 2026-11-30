# PHY-js-base-tokenizer

<p align="left">
  <a href="#"><img alt="PyPI" src="https://img.shields.io/pypi/v/phy-js-base-tokenizer.svg"></a>
  <a href="#"><img alt="Python Versions" src="https://img.shields.io/pypi/pyversions/phy-js-base-tokenizer.svg"></a>
  <a href="#"><img alt="License" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
</p>

Javascript tokenizer that conforms the base-tokenizor protocol of project `phy`.

This project is part of [`phy`](https://github.com/phy-precompiler).

## Install

```shell
pip install phy-js-base-tokenizer
```

## How to use

```python
from io import StringIO
from phy_js_base_tokenizer import JavascriptsBaseToknzer

code = '''const x = /abc/g;'''
code_str_readline = StringIO(code).readline

js_tokenizer = JavascriptsBaseToknzer()
for _token in js_tokenizer.generate_toks(code_str_readline):
    print(_token)
```

# Develop

Build the package with `uv`:

```shell
uv build
```