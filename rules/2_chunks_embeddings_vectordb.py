from pathlib import Path
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS


# ---------------- CONFIG ----------------
BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "../dataset/embeddings"

TEXT_RAW = DATASET_DIR / "text_pdf_raw.json"
TABLE_RAW = DATASET_DIR / "table_pdf_raw.json"

TEXT_CHUNKS_PATH = DATASET_DIR / "text_chunks.json"
TABLE_CHUNKS_PATH = DATASET_DIR / "table_chunks.json"

TEXT_DB_PATH = DATASET_DIR / "vectorstore_text"
TABLE_DB_PATH = DATASET_DIR / "vectorstore_tables"


splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ".", " ", ""]
)


# ---------------- UTILS ----------------
def save_json(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


# ---------------- CHUNKING ----------------
def chunking_text() -> list[dict]:
    text_dataset = load_json(TEXT_RAW)
    text_chunks = []

    for entry in text_dataset:
        chunks = splitter.split_text(entry["text"])
        for c in chunks:
            text_chunks.append({"page": entry["page"], "content": c})

    save_json(text_chunks, TEXT_CHUNKS_PATH)
    print(f"{len(text_chunks)} chunks di testo creati e salvati in {TEXT_CHUNKS_PATH}")
    return text_chunks


def table_to_markdown(columns, rows):
    header = " | ".join("" if c is None else str(c) for c in columns)
    sep = " | ".join(["---"] * len(columns))
    lines = [header, sep]

    for r in rows:
        line = " | ".join("" if v is None else str(v) for v in r)
        lines.append(line)

    return "\n".join(lines)


def chunking_tables() -> list[dict]:
    table_dataset = load_json(TABLE_RAW)
    table_chunks = []

    for entry in table_dataset:
        markdown_table = table_to_markdown(
            entry["columns"],
            [list(row.values()) for row in entry["data"]]
        )
        chunks = splitter.split_text(markdown_table)
        for c in chunks:
            table_chunks.append({"page": entry["page"], "content": c})

    save_json(table_chunks, TABLE_CHUNKS_PATH)
    print(f"{len(table_chunks)} chunks di tabelle creati e salvati in {TABLE_CHUNKS_PATH}")
    return table_chunks

# ---------------- EMBEDDINGS ----------------
def build_vectorstore(chunks: list[dict], db_path: Path):
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}  # usa "cuda" se hai GPU
    )

    texts = [c["content"] for c in chunks]
    vectorstore = FAISS.from_texts(texts, embedding=embeddings)
    vectorstore.save_local(str(db_path))

    print(f"Vectorstore salvato in {db_path}")
    return vectorstore

# ---------------- MAIN ----------------
if __name__ == "__main__":
    print("***** Generazione dei chunks *****")
    text_chunks = chunking_text()
    table_chunks = chunking_tables()

    print("\n***** Generazione degli embeddings *****")
    text_db = build_vectorstore(text_chunks, TEXT_DB_PATH)
    table_db = build_vectorstore(table_chunks, TABLE_DB_PATH)

    print("\n***** Completato: chunks + embeddings salvati *****")
