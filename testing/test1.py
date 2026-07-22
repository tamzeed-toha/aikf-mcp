# /// script
# dependencies = [
#     "casadi==3.7.2",
#     "do-mpc==5.1.1",
#     "marimo",
#     "matplotlib==3.11.1",
#     "numpy==2.5.1",
#     "pybounds==0.1.0",
#     "sympy==1.14.0",
# ]
# requires-python = ">=3.13"
# ///

import marimo

__generated_with = "0.23.14"
app = marimo.App(width="columns")

with app.setup:
    import pybounds as pb
    import marimo as mo



@app.cell
def _():
    "this is a test cell"
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # plan


    # goal:
    - to make ai-kalman filter easy to use for any system (primary goal)


    # inputs:
    - dynamics function f and measurement function h
    ## optionals:
    - system description
    - sensor proterties
    - if this is a real system: how to execute the system

    outputs:
    - fully trained ai kalman filter.
    - at least one example trajectory and its analysis. maybe it can simulate many motifs to see which one is the most observable and include them in analysis.
    - comparison with ekf, ukf and vanilla kf.\
    - code for real time use. the whole purpose of this project is to build a real time ai kalman filter estimate for any system.

    future plan: (ai agents discard this for now)
    - maybe include observable motifs in control strategy so that ai kalman filter can shine.
    - hosting a website for this.
    """)
    return


@app.cell
def _():
    return


@app.cell(column=1)
def _():
    return


@app.cell(column=2)
def _():
    return


if __name__ == "__main__":
    app.run()
