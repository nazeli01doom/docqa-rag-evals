# Retrieval-Augmented Generation (RAG)

RAG means the system first retrieves relevant passages from a document collection and only then asks the language model to answer using those passages. This grounds the answer in real sources and reduces hallucinations.

A typical RAG pipeline has four stages: chunking the documents into small passages, indexing them (with embeddings or keyword statistics such as BM25), retrieving the top-k passages for a user question, and generating an answer that cites the retrieved passages.

Chunk size matters. Chunks that are too large dilute the signal and waste context window. Chunks that are too small lose the surrounding meaning. A common starting point is 150 to 300 words with a small overlap between neighbouring chunks.
