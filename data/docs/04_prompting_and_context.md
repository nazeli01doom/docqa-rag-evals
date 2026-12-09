# Prompting and context management

A good RAG prompt tells the model to answer only from the provided context, to cite the source of each claim, and to say that it does not know when the context does not contain the answer. Refusing to guess is a feature, not a bug.

Context windows are limited and every token costs money and latency. Retrieve fewer, better passages rather than many weak ones. Reranking the top candidates with a stronger model can improve precision at the cost of extra latency.

Prompt caching lets a provider reuse the processing of a long, repeated prefix such as a system prompt or a document set, which lowers cost and speeds up repeated requests.
