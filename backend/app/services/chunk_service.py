from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import (
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=[
        "\n\n",
        "\n",
        ". ",
        " ",
        ""
    ]
)


def chunk_text(text: str, debug: bool = False):
    """
    Split large text into chunks.
    """

    chunks = text_splitter.split_text(text)

    if debug:
        print(f"\nGenerated {len(chunks)} chunks\n")

        for i, chunk in enumerate(chunks):
            print(f"Chunk {i + 1}")
            print(f"Length : {len(chunk)} characters")
            print("-" * 60)
            print(chunk[:150])   # Preview first 150 chars
            print("-" * 60)

    return chunks
