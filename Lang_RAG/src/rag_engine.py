import argparse
from rag_engine import build_rag_chain


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--session_id", required=True)
    args = parser.parse_args()

    chain = build_rag_chain()

    print("RAG CLI ready. Type 'exit' to quit.")

    while True:
        question = input("\n> ")

        if question.lower() == "exit":
            break

        response = chain.invoke(
            {"question": question},
            config={"configurable": {"session_id": args.session_id}},
        )

        print("\n", response)


if __name__ == "__main__":
    main()