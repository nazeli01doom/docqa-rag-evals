# Evaluating LLM applications (evals)

Evals are automated tests that measure whether an LLM application answers correctly. Without evals, every change to a prompt, model or retrieval setting is a guess.

An eval set is a list of questions with expected facts. For RAG, two things are measured separately. Retrieval quality asks whether the correct source was found in the top-k results; a common metric is hit rate at k. Answer quality asks whether the final answer contains the required facts and avoids unsupported claims.

Run evals in continuous integration so a regression is caught before release. In 2024 an Air Canada chatbot promised a customer a refund under a policy that did not exist, and a tribunal held the airline responsible for what its chatbot said. Checking answers before customers see them prevents this kind of failure.
