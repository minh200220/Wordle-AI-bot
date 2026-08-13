import streamlit as st

from wordle import run_wordle_stream


st.set_page_config(
    page_title="AI Wordle Agent",
    layout="centered",
)

st.html(
    """
    <style>
    .wordle-row {
        display: flex;
        gap: 8px;
        margin: 8px 0 18px 0;
    }

    .wordle-tile {
        width: 55px;
        height: 55px;

        display: flex;
        align-items: center;
        justify-content: center;

        font-size: 26px;
        font-weight: 700;

        color: white;
        border-radius: 6px;

        box-sizing: border-box;
    }

    .wordle-tile.correct {
        background-color: #538d4e;
        border: 2px solid #538d4e;
    }

    .wordle-tile.present {
        background-color: #b59f3b;
        border: 2px solid #b59f3b;
    }

    .wordle-tile.absent {
        background-color: #3a3a3c;
        border: 2px solid #3a3a3c;
    }
    </style>
    """
)

st.title("🤖 AI Wordle Agent")
st.write("Watch the AI solve today's Wordle.")


def display_guess(guess_data):
    word = guess_data["word"]
    results = guess_data["result"]

    tiles = []

    for i, result_data in enumerate(results):
        letter = word[i].upper()
        result = result_data["result"]

        tiles.append(
            f"""
            <div class="wordle-tile {result}">
                {letter}
            </div>
            """
        )

    st.html(
        f"""
        <div class="wordle-row">
            {''.join(tiles)}
        </div>
        """
    )


if "game" not in st.session_state:
    st.session_state.game = None


if st.button("▶️ Start AI", use_container_width=True):

    guesses = []

    board = st.empty()

    result_area = st.empty()

    try:

        for event in run_wordle_stream():

            # -------------------------
            # New guess
            # -------------------------
            if event["type"] == "guess":

                guesses.append(
                    {
                        "word": event["word"],
                        "result": event["result"],
                    }
                )

                # Re-render board immediately
                with board.container():

                    st.subheader(
                        f"Guesses: {len(guesses)} / 6"
                    )

                    for i, guess in enumerate(guesses):

                        st.write(f"Guess {i + 1}")

                        display_guess(guess)

            # -------------------------
            # Final agent response
            # -------------------------
            elif event["type"] == "agent_result":

                with result_area.container():

                    st.divider()

                    st.subheader("Agent Result")

                    st.write(event["text"])

    except Exception as e:

        st.error("Failed to run Wordle agent.")
        st.exception(e)


if st.session_state.game:

    game = st.session_state.game
    guesses = game["guesses"]

    st.subheader(
        f"Guesses: {len(guesses)} / 6"
    )

    for i, guess in enumerate(guesses):
        st.write(f"Guess {i + 1}")

        display_guess(guess)

    st.divider()

    st.subheader("Agent Result")

    st.write(
        game["agent_result"]["messages"][-1].text
    )