from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader
)
from langchain_core.documents import Document


def load_documents() -> list[Document]:
    loader = DirectoryLoader(
        path="data/documents/gitlab-handbook-dataset",
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        recursive=True,
        show_progress=True
    )

    return loader.load()