import json

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
import requests

load_dotenv()

guess_history = []


@tool
def guess_word(guess: str) -> str:
    """Submit a 5-letter word to the Wordle API."""

    if len(guess) != 5:
        return "ERROR: Guess must contain exactly 5 letters."

    if len(guess_history) >= 6:
        return "ERROR: Maximum of 6 guesses reached."

    response = requests.get(
        "https://wordle.votee.dev:8000/word/chair",
        params={
            "guess": guess,
            "size": 5,
        },
    )

    response.raise_for_status()

    result = response.json()

    guess_history.append({
        "word": guess,
        "result": result,
    })

    return json.dumps(result)


llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0,
    max_tokens=None,
    timeout=30,
    max_retries=0,
)
tools = [guess_word]
SYSTEM_PROMPT = """
You are a Wordle solving agent.

Your goal is to guess the hidden 5-letter word.

Rules:
- Every guess must contain exactly 5 letters.
- You have a maximum of 6 guesses.
- You must use the guess_word tool to submit every guess.
- Do not claim a guess is correct without calling the tool.
- Analyze the result of every guess before choosing the next guess.
- "correct" means the letter is in the correct position.
- "present" means the letter exists in the word but is in the wrong position.
- "absent" means the letter does not exist in the word, subject to normal
  Wordle duplicate-letter rules.
- Keep track of all constraints from previous guesses.
- If the API reports all letters as correct, the word has been solved.
- Never make more than 6 guesses.

After solving the word, report that you won.

If you reach 6 guesses without solving it, report that you could not guess the word.
"""
agent = create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)


def run_wordle_stream():

    current_guess = None

    for event in agent.stream(
        {
            "messages": [
                HumanMessage(content="Solve today's Wordle.")
            ]
        },
        stream_mode="updates",
    ):

        # -------------------------
        # MODEL UPDATE
        # -------------------------
        if "model" in event:

            messages = event["model"].get("messages", [])

            for message in messages:

                # LLM is requesting a tool call
                for tool_call in getattr(message, "tool_calls", []):

                    if tool_call["name"] == "guess_word":
                        current_guess = tool_call["args"]["guess"]

                # LLM produced final text
                text = getattr(message, "text", "")

                if text and not getattr(message, "tool_calls", None):

                    yield {
                        "type": "agent_result",
                        "text": text,
                    }

        # -------------------------
        # TOOL UPDATE
        # -------------------------
        if "tools" in event:

            messages = event["tools"].get("messages", [])

            for message in messages:

                if getattr(message, "name", None) == "guess_word":

                    result = json.loads(message.content)

                    yield {
                        "type": "guess",
                        "word": current_guess,
                        "result": result,
                    }

def main():
    print("Hello from langchain!")
    for event in run_wordle_stream():
        print("=" * 50)
        print(event)
        print("=" * 50)


if __name__ == "__main__":
    main()
