"""Draws the seven figures of this folder. Run from anywhere: python figures_added_december_24/run_all.py"""
import os, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
for f in ("fig_I_5.py", "fig_5_3.py", "fig_14_2.py", "fig_18_3.py", "fig_21_6.py", "fig_26_1.py", "fig_Concl_2.py"):
    runpy.run_path(os.path.join(HERE, f), run_name="__main__")
