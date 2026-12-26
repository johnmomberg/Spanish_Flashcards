import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _(
    category,
    direction,
    guess_word,
    i,
    mo,
    next_word,
    show_answer,
    shown_values,
    shown_word,
    subcategory,
):
    # Main 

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
async def _():
    # Imports 
    import marimo as mo 
    import random
    import pandas as pd
    import sys 
    import urllib 

    # This is necessary to make the Marimo notebook see the spreadsheet if its running online 
    if sys.platform == "emscripten": 
        import micropip
        await micropip.install("openpyxl") 

    return mo, pd, random, sys, urllib


@app.cell
def _(mo, pd, sys, urllib):
    # Load spreadsheet 


    # Make it work if its running online via marimo.app 
    if sys.platform == "emscripten":
        raw_url = "https://raw.githubusercontent.com/johnmomberg/Spanish_Flashcards/main/public/spanish_words.xlsx"
        local_path = "/tmp/spanish_words.xlsx"
        urllib.request.urlretrieve(raw_url, local_path)
        df = pd.read_excel(local_path, engine="openpyxl")

    # Otherwise, just use the local file 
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
        # If not specified, load all words 
        if category is not None:
            df = df[df['Category'] == category]

        # Filter by subcategory, if specified 
        # If not specified, load all words in the specified category 
        if subcategory is not None:
            df = df[df['Subcategory'] == subcategory]

        # Extract vocabulary
        english = df['English'].tolist()
        spanish = df['Spanish'].tolist()

        return english, spanish




    # Dropdown selector to choose category 
    # Include a None option 
    categories = [None] + df['Category'].dropna().unique().tolist() 
    category = mo.ui.dropdown(
        options=categories,
        label="Category: ",
        value=categories[0]
    )



    return category, df, load_words


@app.cell
def _(category, df, mo):
    # Dropdown selector to select subcategory: 
    # Options depend on the selected value of the Category dropdown 
    # Include a None option to select all subcategories 
    subcategories = [None] + (df.loc[df['Category'] == category.value, 'Subcategory'].dropna().unique().tolist())
    subcategory = mo.ui.dropdown(
        options=subcategories,
        label="Subcategory: ",
        value=subcategories[0]
    )
    return (subcategory,)


@app.cell
def _(category, load_words, subcategory):
    # Load words based on selected category and subcategory 

    english, spanish = load_words(
        category=category.value,
        subcategory=subcategory.value 
    )

    return english, spanish


@app.cell
def _(mo):
    # Select flashcard direction (which side to show and which side to guess)
    direction = mo.ui.dropdown(
        options=["Show English", "Show Spanish"],
        value="Show English",
        label="Flashcard direction:"
    )

    return (direction,)


@app.cell
def _(direction, english, spanish):
    # Choose which language to show depending on the value of the direction dropdown selector 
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

    # Button to get next word 
    next_word = mo.ui.button(
        label="Next word",
        on_click=lambda _: (
            set_show_answer(False),
            random_func(len(shown_values)-1)
        )
    )

    # Button to show answer 
    show_answer = mo.ui.button(
        label="Show answer",
        on_click=lambda _: set_show_answer(True)
    )

    return get_show_answer, next_word, show_answer


@app.cell
def _(get_show_answer, guess_values, mo, next_word, shown_values):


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


    return guess_word, i, shown_word


@app.cell
def _(shown_values):
    # Print all shown values (for testing purposes) 

    shown_values 

    return


@app.cell
def _(guess_values):
    # Print array of answers (for testing purposes) 

    guess_values 

    return


if __name__ == "__main__":
    app.run()
