from langchain_community.document_loaders import WebBaseLoader
from pathlib import Path

urls = [
    "https://handbook.gitlab.com/handbook/engineering/",
    "https://handbook.gitlab.com/handbook/security/",
    "https://handbook.gitlab.com/handbook/people-group/"
]

def load_documents():
    """Loads documents from the specified URLs and saves them to the data/documents folder."""
    loader = WebBaseLoader(web_paths=urls)

    docs = loader.load()

    folder = Path("data/documents")
    folder.mkdir(parents=True, exist_ok=True)

    for i, doc in enumerate(docs):
        file = folder / f"document_{i}.txt"
        file.write_text(doc.page_content, encoding="utf-8")

    return docs