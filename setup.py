import platform
import sys
import sysconfig

from Cython.Build import cythonize
from setuptools import Extension, setup

# Metadata lives in pyproject.toml; this file only describes the C extension.

sources = [
    "xpress9.pyx",
    "src/Xpress9Wrapper.c",
    "src/Xpress9DecLz77.c",
    "src/Xpress9EncLz77.c",
    "src/Xpress9DecHuffman.c",
    "src/Xpress9EncHuffman.c",
    "src/Xpress9Misc.c",
]

extra_link_args = []
if sys.platform == "win32":
    extra_compile_args = ["/O2", "/DBUILD_STATIC"]
elif sys.platform == "darwin":
    extra_compile_args = ["-O3"]
else:
    # Python's own CFLAGS include -g; without -g0/-s the debug info and symbol
    # table end up in the shipped .so and bloat the Linux wheels.
    extra_compile_args = ["-O2", "-fPIC", "-g0"]
    extra_link_args = ["-s"]

# Build against the stable ABI (abi3) so one wheel per platform covers CPython 3.9
# and every later version. Interpreters that can't use it (3.8, free-threaded
# builds, PyPy) fall back to a regular version-specific build.
use_limited_api = (
    platform.python_implementation() == "CPython"
    and sys.version_info >= (3, 9)
    and not sysconfig.get_config_var("Py_GIL_DISABLED")
)

define_macros = []
options = {}
if use_limited_api:
    define_macros.append(("Py_LIMITED_API", "0x03090000"))
    options["bdist_wheel"] = {"py_limited_api": "cp39"}

xpress9_module = Extension(
    "xpress9",
    sources=sources,
    include_dirs=["include"],
    define_macros=define_macros,
    extra_compile_args=extra_compile_args,
    extra_link_args=extra_link_args,
    py_limited_api=use_limited_api,
)

setup(
    ext_modules=cythonize([xpress9_module]),
    options=options,
)
