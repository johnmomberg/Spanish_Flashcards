import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
async def _():
    import marimo as mo 
    import random
    import pandas as pd
    import sys 
    import urllib 

    if sys.platform == "emscripten": 
        import micropip
        await micropip.install("openpyxl") 

    return mo, pd, random, sys, urllib


@app.cell
def _(mo, pd, sys, urllib):




    if sys.platform == "emscripten":
        raw_url = "https://raw.githubusercontent.com/johnmomberg/Spanish_Flashcards/main/public/spanish_words.xlsx"
        local_path = "/tmp/spanish_words.xlsx"
        urllib.request.urlretrieve(raw_url, local_path)
        df = pd.read_excel(local_path, engine="openpyxl")
    else:
        df = pd.read_excel(str(mo.notebook_location() / "public" / "spanish_words.xlsx"), engine="openpyxl")



    # Load english and spanish words that match a category/subcategory from the spreadsheet 
    def load_words(
        df=df, 
        category=None,
        subcategory=None
    ):

        # Fill in blank category/subcategory cells
        df[['Category', 'Subcategory']] = (
            df[['Category', 'Subcategory']].ffill()
        )

        # Remove rows without English or Spanish words
        df = df.dropna(subset=['English', 'Spanish'])

        # Filter by category, if specified
        if category is not None:
            df = df[df['Category'] == category]

        # Filter by subcategory, if specified
        if subcategory is not None:
            df = df[df['Subcategory'] == subcategory]

        # Extract vocabulary
        english = df['English'].tolist()
        spanish = df['Spanish'].tolist()

        return english, spanish



    # Get unique categories
    categories = df['Category'].dropna().unique().tolist() + [None]

    # Dropdown selectors
    category = mo.ui.dropdown(
        options=categories,
        label="Category: ",
        value=categories[0]
    )



    return category, df, load_words


@app.cell
def _(category, df):
    # Get subcategories belonging to the selected category
    subcategories = (
        df.loc[df['Category'] == category.value, 'Subcategory']
        .dropna()
        .unique()
        .tolist()
    ) + [None]
    return (subcategories,)


@app.cell
def _(mo, subcategories):

    subcategory = mo.ui.dropdown(
        options=subcategories,
        label="Subcategory: ",
        value=subcategories[0]
    )
    return (subcategory,)


@app.cell
def _(category, load_words, subcategory):

    english, spanish = load_words(
        category=category.value,
        subcategory=subcategory.value 
    )
    return english, spanish


@app.cell
def _(mo):

    # Select flashcard direction
    direction = mo.ui.dropdown(
        options=["Show English", "Show Spanish"],
        value="Show English",
        label="Flashcard direction:"
    )

    return (direction,)


@app.cell
def _(direction, english, spanish):
    if direction.value == "Show Spanish": 
        shown_values = spanish 
        guess_values = english 
    elif direction.value == "Show English": 
        shown_values = english 
        guess_values = spanish 
    return guess_values, shown_values


@app.cell
def _(mo, random, shown_values):

    def random_func(N): 
        return random.randint(0, N)

    # State controlling answer visibility
    get_show_answer, set_show_answer = mo.state(False)

    # Buttons
    next_word = mo.ui.button(
        label="Next word",
        on_click=lambda _: (
            set_show_answer(False),
            random_func(len(shown_values)-1)
        )
    )

    show_answer = mo.ui.button(
        label="Show answer",
        on_click=lambda _: set_show_answer(True)
    )
    return get_show_answer, next_word, show_answer


@app.cell
def _(
    category,
    direction,
    get_show_answer,
    guess_values,
    mo,
    next_word,
    show_answer,
    shown_values,
    subcategory,
):


    # Current index
    i = next_word.value 
    if i is None:
        i = 0 
    if type(i) is tuple: 
        i = i[1] 

    shown_word = mo.md(f"Question: '{shown_values[i]}'")

    # Answer
    if get_show_answer():
        guess_word = mo.md(f"Answer: '{guess_values[i]}'")
    else:
        guess_word = mo.md("Answer: _____")

    mo.vstack([
        category,
        subcategory, 
        direction,
        next_word,
        show_answer, 
        mo.md(f"{i} / {len(shown_values)-1}"), 
        shown_word,
        guess_word, 
    ])

    return


@app.cell
def _(shown_values):
    shown_values 
    return


if __name__ == "__main__":
    app.run()
