import os
import pickle
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

VECTOR_DB = "data/vector_db"
DOCS_FOLDER = "data/docs"

os.makedirs(VECTOR_DB, exist_ok=True)

vectorizer_file = os.path.join(VECTOR_DB, "vectorizer.pkl")
docs_file = os.path.join(VECTOR_DB, "docs.pkl")
vectors_file = os.path.join(VECTOR_DB, "vectors.pkl")


# -----------------------------
# Extract text from PDF
# -----------------------------
def extract_text_from_pdf(file_path):

    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"

    return text


# -----------------------------
# Split text into chunks
# -----------------------------
def chunk_text(text, chunk_size=400, overlap=50):

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


# -----------------------------
# Ingest PDF into vector DB
# -----------------------------
def ingest_pdf(file_path):

    text = extract_text_from_pdf(file_path)

    chunks = chunk_text(text)

    if os.path.exists(docs_file):
        with open(docs_file, "rb") as f:
            docs = pickle.load(f)
    else:
        docs = []

    docs.extend(chunks)

    vectorizer = TfidfVectorizer(stop_words="english")

    vectors = vectorizer.fit_transform(docs)

    with open(vectorizer_file, "wb") as f:
        pickle.dump(vectorizer, f)

    with open(docs_file, "wb") as f:
        pickle.dump(docs, f)

    with open(vectors_file, "wb") as f:
        pickle.dump(vectors, f)


# -----------------------------
# Search relevant chunks
# -----------------------------
def search_docs(query, top_k=3):

    if not os.path.exists(vectorizer_file):
        return None

    with open(vectorizer_file, "rb") as f:
        vectorizer = pickle.load(f)

    with open(docs_file, "rb") as f:
        docs = pickle.load(f)

    with open(vectors_file, "rb") as f:
        vectors = pickle.load(f)

    query_vec = vectorizer.transform([query])

    scores = (vectors * query_vec.T).toarray().flatten()

    if scores.max() == 0:
        return None

    top_indices = np.argsort(scores)[-top_k:][::-1]

    results = [docs[i] for i in top_indices]

    return "\n".join(results)