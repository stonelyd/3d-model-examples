"""Build named parts: python build/run.py [--lab] module:function[(args)] ..."""
import os, sys, time
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from interfaces import *
import importlib
def main(names, where):
    for nm in names:
        m, f = nm.split(":", 1); mod = importlib.import_module("parts." + m)
        r = eval(f if "(" in f else f + "()", vars(mod))
        for p in (r if isinstance(r, (list, tuple)) else [r]): p.push(where)
if __name__ == "__main__":
    a = sys.argv[1:]; w = "lab" if "--lab" in a else "cad"; main([x for x in a if x != "--lab"], w)
