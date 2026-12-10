from pathlib import Path

def load_documents():
    documents = {}

    folder = Path("Smart_Healthcare_Knowledge_Base")

    for file in folder.glob("*.txt"):
        documents[file.name] = file.read_text(
            encoding="utf-8"
        )

    return documents


def retriever(question):
    documents = load_documents()
    question = question.lower()

    for filename, content in documents.items():
        if question in content.lower():
            return filename, content

    return None, None
