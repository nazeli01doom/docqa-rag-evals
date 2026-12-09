import argparse

from .pipeline import DocQA


def main() -> None:
    p = argparse.ArgumentParser(description="Ask questions about the documents in data/docs")
    p.add_argument("question")
    p.add_argument("-k", type=int, default=3, help="passages to retrieve")
    p.add_argument("--docs", default=None, help="directory with .md files")
    a = p.parse_args()
    qa = DocQA(a.docs) if a.docs else DocQA()
    res = qa.ask(a.question, k=a.k)
    print(res.answer, "\n\nSources:")
    for i, c in enumerate(res.sources, 1):
        print(f"  [{i}] {c.source} (chunk {c.index})")


if __name__ == "__main__":
    main()
