Prototype: pybind11 LOB binding

This folder contains a minimal prototype for a C++ LOB bound to Python via pybind11.
It is a placeholder to demonstrate the build layout; building requires pybind11 and a C++ toolchain.

Files:
- lob.cpp: minimal C++ class
- setup.py: optional build script

To build locally (example):

```bash
cd prototypes/lob_pybind
python -m pip install pybind11
python setup.py build_ext --inplace
```
