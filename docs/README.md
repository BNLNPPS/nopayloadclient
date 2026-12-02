# How to build the documentation

The documentation is built using [Sphinx](https://www.sphinx-doc.org/en/master/). To build the html files, execute

```shell
pip install -r requirements.txt
make html
```

The output is written to `build/html/`, open `build/html/index.html` in a browser.

The packages required to build the documentation are listed in [requirements.txt](requirements.txt).
