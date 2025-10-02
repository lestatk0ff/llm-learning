import os
from dotenv import load_dotenv


def main():
    load_dotenv()
    print("Hello from llm-learning!")
    print("OPENAI_API_KEY:", os.getenv("OPENAI_API_KEY"))


if __name__ == "__main__":
    main()
