"""OpenAI Responses API client."""
from typing import Union, List, Optional, Any, Iterator, Callable
from tools.base import Tool


class ResponsesClient(Tool):
    """
    Client for OpenAI Responses API.

    Supports text generation, structured outputs, streaming, file inputs, and background tasks.
    """

    def __init__(self, default_model: str = "gpt-5-mini"):
        """
        Initialize the Responses client.

        Args:
            default_model: Default model to use for requests
        """
        super().__init__()
        self.api_key = self.require_env("OPENAI_API_KEY")
        self.default_model = default_model
        self._client = None

    def _get_client(self):
        """Get or create OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError:
                raise ImportError(
                    "openai package required. Install: pip install openai"
                )
            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def _is_pydantic_model(self, obj: Any) -> bool:
        """Check if object is a Pydantic BaseModel."""
        try:
            from pydantic import BaseModel
            return isinstance(obj, type) and issubclass(obj, BaseModel)
        except ImportError:
            return False

    def upload_file(self, file_path: str) -> str:
        """
        Upload a file and return its file_id for reuse in multiple queries.

        Args:
            file_path: Local file path to upload

        Returns:
            The file_id that can be used in generate() calls

        Example:
            >>> client = ResponsesClient()
            >>> file_id = client.upload_file("document.pdf")
            >>> result1 = client.generate("Extract names", file_id=file_id, schema=NamesSchema)
            >>> result2 = client.generate("Extract dates", file_id=file_id, schema=DatesSchema)
        """
        client = self._get_client()
        file = client.files.create(
            file=open(file_path, "rb"),
            purpose="user_data"
        )
        return file.id

    def generate(
        self,
        input: Union[str, List[dict]],
        model: Optional[str] = None,
        schema: Optional[Any] = None,
        reasoning_effort: str = "medium",
        full_response: bool = False,
        file_id: Optional[str] = None,
        file_url: Optional[str] = None,
        **kwargs
    ) -> Union[str, Any]:
        """
        Generate a response.

        Args:
            input: Text string or list of message dicts
            model: Model to use (overrides default)
            schema: Pydantic BaseModel for structured output
            reasoning_effort: Reasoning level (low, medium, high)
            full_response: Return full response object instead of just text
            file_id: Optional file_id from a previously uploaded file
            file_url: Optional URL to an external file (e.g., S3 bucket)
            **kwargs: Additional parameters for OpenAI API

        Returns:
            String by default, or full response object if full_response=True
            If schema provided, returns parsed object

        Example:
            >>> client = ResponsesClient()
            >>> text = client.generate("What is Python?")
            >>> # With structured output
            >>> from pydantic import BaseModel
            >>> class Answer(BaseModel):
            ...     topic: str
            ...     summary: str
            >>> answer = client.generate("Explain Python", schema=Answer)
            >>> # With file_id (reuse uploaded file)
            >>> file_id = client.upload_file("document.pdf")
            >>> result1 = client.generate("Extract names", file_id=file_id, schema=NamesSchema)
            >>> result2 = client.generate("Extract dates", file_id=file_id, schema=DatesSchema)
            >>> # With file_url (S3 or external URL)
            >>> result = client.generate("Summarize", file_url="https://bucket.s3.amazonaws.com/doc.pdf")
        """
        client = self._get_client()
        model = model or self.default_model

        # Format input
        if isinstance(input, str):
            # Build content list
            content = [{"type": "input_text", "text": input}]

            # Add file if provided
            if file_id:
                content.append({"type": "input_file", "file_id": file_id})
            elif file_url:
                content.append({"type": "input_file", "file_url": file_url})

            # Create message structure
            if file_id or file_url:
                messages = [{"role": "user", "content": content}]
            else:
                messages = [{"role": "user", "content": input}]
        else:
            messages = input

        # Build request parameters
        params = {
            "model": model,
            "input": messages,
            "reasoning": {"effort": reasoning_effort},
            **kwargs
        }

        # Handle structured output
        if schema and self._is_pydantic_model(schema):
            response = client.responses.parse(text_format=schema, **params)
            return response.output_parsed if not full_response else response
        else:
            response = client.responses.create(**params)
            return response.output_text if not full_response else response

    async def agenerate(
        self,
        input: Union[str, List[dict]],
        model: Optional[str] = None,
        schema: Optional[Any] = None,
        reasoning_effort: str = "medium",
        full_response: bool = False,
        file_id: Optional[str] = None,
        file_url: Optional[str] = None,
        **kwargs
    ) -> Union[str, Any]:
        """
        Async version of generate.

        Args:
            Same as generate()

        Returns:
            Same as generate()
        """
        # Note: OpenAI SDK handles async internally
        return self.generate(
            input=input,
            model=model,
            schema=schema,
            reasoning_effort=reasoning_effort,
            full_response=full_response,
            file_id=file_id,
            file_url=file_url,
            **kwargs
        )

    def stream(
        self,
        input: Union[str, List[dict]],
        model: Optional[str] = None,
        schema: Optional[Any] = None,
        callback: Optional[Callable[[str], None]] = None,
        **kwargs
    ) -> Iterator[str]:
        """
        Stream response chunks.

        Args:
            input: Text string or list of message dicts
            model: Model to use (overrides default)
            schema: Pydantic BaseModel for structured output
            callback: Optional function to call with each chunk
            **kwargs: Additional parameters for OpenAI API

        Yields:
            Text chunks as they arrive

        Example:
            >>> client = ResponsesClient()
            >>> for chunk in client.stream("Tell me a story"):
            ...     print(chunk, end="", flush=True)
            >>> # With callback
            >>> def on_chunk(text):
            ...     print(text, end="")
            >>> list(client.stream("Story", callback=on_chunk))
        """
        client = self._get_client()
        model = model or self.default_model

        # Format input
        if isinstance(input, str):
            messages = [{"role": "user", "content": input}]
        else:
            messages = input

        # Build request parameters
        params = {
            "model": model,
            "input": messages,
            "stream": True,
            **kwargs
        }

        # Handle structured streaming
        if schema and self._is_pydantic_model(schema):
            with client.responses.stream(text_format=schema, **params) as stream:
                for event in stream:
                    if event.type == "response.output_text.delta":
                        chunk = event.delta
                        if callback:
                            callback(chunk)
                        yield chunk
        else:
            stream = client.responses.create(**params)
            for event in stream:
                if event.type == "response.output_text.delta":
                    chunk = event.delta
                    if callback:
                        callback(chunk)
                    yield chunk

    async def astream(
        self,
        input: Union[str, List[dict]],
        model: Optional[str] = None,
        schema: Optional[Any] = None,
        callback: Optional[Callable[[str], None]] = None,
        **kwargs
    ) -> Iterator[str]:
        """Async version of stream."""
        return self.stream(
            input=input,
            model=model,
            schema=schema,
            callback=callback,
            **kwargs
        )

    def generate_with_file(
        self,
        text: str,
        file_path: Optional[str] = None,
        file_url: Optional[str] = None,
        model: Optional[str] = None,
        schema: Optional[Any] = None,
        full_response: bool = False,
        **kwargs
    ) -> Union[str, Any]:
        """
        Generate response with file input.

        Args:
            text: Text prompt
            file_path: Local file path to upload
            file_url: URL to external file
            model: Model to use (overrides default)
            schema: Pydantic BaseModel for structured output
            full_response: Return full response object
            **kwargs: Additional parameters

        Returns:
            Generated text or full response object
            If schema provided, returns parsed object

        Example:
            >>> client = ResponsesClient()
            >>> summary = client.generate_with_file(
            ...     "Summarize this document",
            ...     file_path="document.pdf"
            ... )
            >>> # With structured output
            >>> from pydantic import BaseModel
            >>> class Summary(BaseModel):
            ...     title: str
            ...     key_points: list[str]
            >>> result = client.generate_with_file(
            ...     "Summarize this document",
            ...     file_path="document.pdf",
            ...     schema=Summary
            ... )
        """
        client = self._get_client()
        model = model or self.default_model

        # Build content
        content = [{"type": "input_text", "text": text}]

        if file_path:
            # Upload file
            file = client.files.create(
                file=open(file_path, "rb"),
                purpose="user_data"
            )
            content.append({"type": "input_file", "file_id": file.id})
        elif file_url:
            content.append({"type": "input_file", "file_url": file_url})
        else:
            raise ValueError("Either file_path or file_url must be provided")

        # Build request parameters
        params = {
            "model": model,
            "input": [{"role": "user", "content": content}],
            **kwargs
        }

        # Handle structured output
        if schema and self._is_pydantic_model(schema):
            response = client.responses.parse(text_format=schema, **params)
            return response.output_parsed if not full_response else response
        else:
            response = client.responses.create(**params)
            return response.output_text if not full_response else response

    async def agenerate_with_file(
        self,
        text: str,
        file_path: Optional[str] = None,
        file_url: Optional[str] = None,
        model: Optional[str] = None,
        schema: Optional[Any] = None,
        full_response: bool = False,
        **kwargs
    ) -> Union[str, Any]:
        """Async version of generate_with_file."""
        return self.generate_with_file(
            text=text,
            file_path=file_path,
            file_url=file_url,
            model=model,
            schema=schema,
            full_response=full_response,
            **kwargs
        )

    def generate_background(
        self,
        input: Union[str, List[dict]],
        model: Optional[str] = None,
        **kwargs
    ) -> Any:
        """
        Start a background generation task.

        Args:
            input: Text string or list of message dicts
            model: Model to use (overrides default)
            **kwargs: Additional parameters

        Returns:
            Background task object with id and status

        Example:
            >>> client = ResponsesClient()
            >>> task = client.generate_background("Long task")
            >>> result = client.wait_for_completion(task)
        """
        client = self._get_client()
        model = model or self.default_model

        # Format input
        if isinstance(input, str):
            messages = [{"role": "user", "content": input}]
        else:
            messages = input

        response = client.responses.create(
            model=model,
            input=messages,
            background=True,
            **kwargs
        )

        return response

    def wait_for_completion(
        self,
        task: Any,
        poll_interval: int = 2,
        timeout: Optional[int] = None
    ) -> str:
        """
        Wait for background task to complete.

        Args:
            task: Background task object from generate_background
            poll_interval: Seconds between status checks
            timeout: Maximum seconds to wait (None for unlimited)

        Returns:
            Generated text when complete

        Example:
            >>> client = ResponsesClient()
            >>> task = client.generate_background("Complex task")
            >>> result = client.wait_for_completion(task, timeout=300)
        """
        import time

        client = self._get_client()
        start_time = time.time()

        while task.status in {"queued", "in_progress"}:
            if timeout and (time.time() - start_time) > timeout:
                raise TimeoutError(f"Task {task.id} did not complete within {timeout}s")

            time.sleep(poll_interval)
            task = client.responses.retrieve(task.id)

        if task.status == "completed":
            return task.output_text
        else:
            raise RuntimeError(f"Task failed with status: {task.status}")

    def cancel_background(self, task_id: str) -> Any:
        """
        Cancel a background task.

        Args:
            task_id: ID of the background task

        Returns:
            Updated task object
        """
        client = self._get_client()
        return client.responses.cancel(task_id)
