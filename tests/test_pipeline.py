from docqa import DocQA
from docqa.generation import NO_ANSWER


def test_retrieval_finds_right_document():
    qa = DocQA()
    top = qa.retrieve("What is the Model Context Protocol?", k=1)[0][0]
    assert top.source == "02_agents_mcp.md"


def test_unknown_question_abstains():
    res = DocQA().ask("What is the capital of France?", use_llm=False)
    assert res.answer == NO_ANSWER and res.sources == []


def test_answer_has_citation():
    res = DocQA().ask("What does prompt caching do?", use_llm=False)
    assert "[1]" in res.answer
