from tools.base import Tool
from tools.openai.responses.client import ResponsesClient
from tools.openai.prompts import TaskPrompts
from tools.models.models import IndexRetrieval


class IndexGenerationTool(Tool):
    def __init__(self, model: str = "gpt-5-mini"):
        super().__init__()
        self.model = model
        self._client = None

    def _get_client(self) -> ResponsesClient:
        if self._client is None:
            self._client = ResponsesClient(default_model=self.model)
        return self._client

    def _create_temp_file(self, file_path: str, num_pages: int = 10) -> str:
        import os
        import tempfile

        try:
            import pypdf
        except ImportError:
            raise ImportError(
                "pypdf is required for PDF extraction. Install it with: pip install pypdf"
            )

        reader = pypdf.PdfReader(file_path)
        writer = pypdf.PdfWriter()

        total_pages = len(reader.pages)
        pages_to_extract = min(num_pages, total_pages)

        for i in range(pages_to_extract):
            writer.add_page(reader.pages[i])

        fd, temp_path = tempfile.mkstemp(suffix=".pdf")
        try:
            with os.fdopen(fd, 'wb') as tmp_file:
                writer.write(tmp_file)
        except Exception:
            os.close(fd)
            raise

        return temp_path

    def generate_index(self, file_path: str) -> IndexRetrieval:
        import os

        temp_path = self._create_temp_file(file_path, num_pages=7)

        try:
            client = self._get_client()
            result = client.generate_with_file(
                text=TaskPrompts.INDEX_GENERATION.value,
                file_path=temp_path,
                schema=IndexRetrieval,
                model=self.model
            )
            return result
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    async def agenerate_index(self, file_path: str) -> IndexRetrieval:
        import os

        temp_path = self._create_temp_file(file_path, num_pages=7)

        try:
            client = self._get_client()
            result = await client.agenerate_with_file(
                text=TaskPrompts.INDEX_GENERATION.value,
                file_path=temp_path,
                schema=IndexRetrieval,
                model=self.model
            )
            return result
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)


if __name__ == "__main__":
    tool = IndexGenerationTool()
    index = tool.generate_index("infoMemo.pdf")
    print(index)