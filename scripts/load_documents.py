
from src.ingestion.document_loader import MarkdownDocumentLoader


def main():

    loader = MarkdownDocumentLoader(
        input_dir="data/raw",
        output_file="data/processed/documents.json"
    )

    documents = loader.run()

    print("\n========== DOCUMENT SUMMARY ==========")

    for document in documents:

        print(f"\nTitle: {document['title']}")
        print(f"Source: {document['source']}")
        print(f"Words: {document['word_count']}")
        print(f"Headings: {len(document['headings'])}")

    print("\nDocument ingestion completed.")


if __name__ == "__main__":
    main()
