
import json
import re
from pathlib import Path


class MarkdownDocumentLoader:

    def __init__(self, input_dir, output_file):

        self.input_dir = Path(input_dir)
        self.output_file = Path(output_file)

    def extract_title(self, content, file_path):
        """
        Extract the first H1 heading.
        Fall back to the filename if no H1 exists.
        """

        match = re.search(
            r"^#\s+(.+)$",
            content,
            re.MULTILINE
        )

        if match:
            return match.group(1).strip()

        return file_path.stem.replace("_", " ").title()

    def extract_headings(self, content):
        """
        Extract Markdown headings with their levels.
        """

        headings = []

        pattern = r"^(#{1,6})\s+(.+)$"

        for match in re.finditer(
            pattern,
            content,
            re.MULTILINE
        ):

            headings.append({
                "level": len(match.group(1)),
                "heading": match.group(2).strip()
            })

        return headings

    def load_document(self, file_path):
        """
        Load and process a single Markdown file.
        """

        content = file_path.read_text(
            encoding="utf-8"
        ).strip()

        if not content:
            print(f"Skipping empty file: {file_path.name}")
            return None

        document = {

            "source": file_path.name,

            "title": self.extract_title(
                content,
                file_path
            ),

            "content": content,

            "headings": self.extract_headings(
                content
            ),

            "word_count": len(content.split())
        }

        return document

    def load_all(self):
        """
        Load every Markdown document in the input directory.
        """

        if not self.input_dir.exists():
            raise FileNotFoundError(
                f"Input directory not found: {self.input_dir}"
            )

        files = sorted(
            self.input_dir.glob("*.md")
        )

        if not files:
            raise ValueError(
                f"No Markdown files found in {self.input_dir}"
            )

        documents = []

        for file_path in files:

            print(f"Loading: {file_path.name}")

            document = self.load_document(file_path)

            if document:
                documents.append(document)

        return documents

    def save_documents(self, documents):
        """
        Save processed documents as JSON.
        """

        self.output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.output_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                documents,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nSaved {len(documents)} documents "
            f"to {self.output_file}"
        )

    def run(self):

        documents = self.load_all()

        self.save_documents(documents)

        return documents
