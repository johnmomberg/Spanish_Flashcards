import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    import marimo as mo 

    mo.ui.slider(
        start=1, 
        stop=10, 
        step=0.1, 
    )


    return


if __name__ == "__main__":
    app.run()
