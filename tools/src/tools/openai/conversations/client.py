"""OpenAI Conversations API client."""
from typing import Optional, List, Dict, Any
from tools.base import Tool


class ConversationClient(Tool):
    """
    Client for OpenAI Conversations API.

    Manages conversation state across multiple Response API calls.
    Provides scalable access to conversations via explicit IDs.
    """

    def __init__(self):
        """Initialize the Conversation client."""
        super().__init__()
        self.api_key = self.require_env("OPENAI_API_KEY")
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

    def create(
        self,
        initial_messages: Optional[List[Dict[str, str]]] = None,
        metadata: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Create a new conversation.

        Args:
            initial_messages: Optional starting messages
            metadata: Optional key-value pairs (max 16, keys max 64 chars, values max 512 chars)

        Returns:
            Conversation ID

        Example:
            >>> client = ConversationClient()
            >>> conv_id = client.create(
            ...     initial_messages=[{"role": "system", "content": "You are helpful"}],
            ...     metadata={"user_id": "user_123", "topic": "support"}
            ... )
        """
        client = self._get_client()

        # Build items from messages
        items = []
        if initial_messages:
            for msg in initial_messages:
                items.append({
                    "type": "message",
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })

        params = {}
        if items:
            params["items"] = items
        if metadata:
            params["metadata"] = metadata

        conversation = client.conversations.create(**params)
        return conversation.id

    def retrieve(self, conversation_id: str) -> Any:
        """
        Get conversation details.

        Args:
            conversation_id: The conversation ID

        Returns:
            Conversation object

        Example:
            >>> client = ConversationClient()
            >>> conv = client.retrieve("conv_123")
            >>> print(conv.metadata)
        """
        client = self._get_client()
        return client.conversations.retrieve(conversation_id)

    def add_message(
        self,
        conversation_id: str,
        content: str,
        role: str = "user"
    ) -> List[Any]:
        """
        Add a message to a conversation.

        Args:
            conversation_id: The conversation ID
            content: Message content
            role: Message role (user, system, assistant)

        Returns:
            List of created items

        Example:
            >>> client = ConversationClient()
            >>> client.add_message("conv_123", "Hello!", role="user")
        """
        client = self._get_client()

        items = client.conversations.items.create(
            conversation_id,
            items=[{
                "type": "message",
                "role": role,
                "content": [{"type": "input_text", "text": content}]
            }]
        )

        return items.data

    def add_messages(
        self,
        conversation_id: str,
        messages: List[Dict[str, str]]
    ) -> List[Any]:
        """
        Add multiple messages to a conversation.

        Args:
            conversation_id: The conversation ID
            messages: List of message dicts with 'role' and 'content'

        Returns:
            List of created items

        Example:
            >>> client = ConversationClient()
            >>> client.add_messages("conv_123", [
            ...     {"role": "user", "content": "Hello"},
            ...     {"role": "user", "content": "How are you?"}
            ... ])
        """
        client = self._get_client()

        items = [
            {
                "type": "message",
                "role": msg.get("role", "user"),
                "content": [{"type": "input_text", "text": msg.get("content", "")}]
            }
            for msg in messages
        ]

        result = client.conversations.items.create(conversation_id, items=items)
        return result.data

    def list_items(
        self,
        conversation_id: str,
        limit: Optional[int] = None,
        include: Optional[List[str]] = None
    ) -> List[Any]:
        """
        List items in a conversation.

        Args:
            conversation_id: The conversation ID
            limit: Maximum number of items to retrieve
            include: Additional data to include (e.g., ["message.output_text.logprobs"])

        Returns:
            List of conversation items

        Example:
            >>> client = ConversationClient()
            >>> items = client.list_items("conv_123", limit=10)
            >>> for item in items:
            ...     if item.type == "message":
            ...         print(f"{item.role}: {item.content}")
        """
        client = self._get_client()

        params = {"limit": limit} if limit else {}
        if include:
            params["include"] = include

        result = client.conversations.items.list(conversation_id, **params)
        return result.data

    def get_item(
        self,
        conversation_id: str,
        item_id: str
    ) -> Any:
        """
        Retrieve a specific item.

        Args:
            conversation_id: The conversation ID
            item_id: The item ID (or "last_id" for most recent)

        Returns:
            Item object

        Example:
            >>> client = ConversationClient()
            >>> last = client.get_item("conv_123", "last_id")
            >>> print(last.content)
        """
        client = self._get_client()
        return client.conversations.items.retrieve(conversation_id, item_id)

    def delete_item(
        self,
        conversation_id: str,
        item_id: str
    ) -> Any:
        """
        Delete an item from a conversation.

        Args:
            conversation_id: The conversation ID
            item_id: The item ID to delete

        Returns:
            Deletion result

        Example:
            >>> client = ConversationClient()
            >>> client.delete_item("conv_123", "msg_abc")
        """
        client = self._get_client()
        return client.conversations.items.delete(conversation_id, item_id)

    def get_history(
        self,
        conversation_id: str,
        limit: Optional[int] = None
    ) -> List[Dict[str, str]]:
        """
        Get conversation history as simple message list.

        Args:
            conversation_id: The conversation ID
            limit: Maximum number of messages to retrieve

        Returns:
            List of dicts with 'role' and 'content' keys

        Example:
            >>> client = ConversationClient()
            >>> history = client.get_history("conv_123", limit=20)
            >>> for msg in history:
            ...     print(f"{msg['role']}: {msg['content']}")
        """
        items = self.list_items(conversation_id, limit=limit)

        history = []
        for item in items:
            if item.type == "message":
                # Extract text content
                content = ""
                if isinstance(item.content, str):
                    content = item.content
                elif isinstance(item.content, list):
                    for c in item.content:
                        if hasattr(c, 'text'):
                            content += c.text
                        elif isinstance(c, dict) and 'text' in c:
                            content += c['text']

                history.append({
                    "role": item.role,
                    "content": content
                })

        return history

    def clear_history(
        self,
        conversation_id: str,
        keep_last: int = 0
    ) -> int:
        """
        Clear conversation history, optionally keeping recent messages.

        Args:
            conversation_id: The conversation ID
            keep_last: Number of recent messages to keep

        Returns:
            Number of items deleted

        Example:
            >>> client = ConversationClient()
            >>> # Delete all but last 10 messages
            >>> deleted = client.clear_history("conv_123", keep_last=10)
            >>> print(f"Deleted {deleted} items")
        """
        items = self.list_items(conversation_id)

        # Determine items to delete
        if keep_last > 0:
            items_to_delete = items[:-keep_last]
        else:
            items_to_delete = items

        # Delete items
        deleted_count = 0
        for item in items_to_delete:
            try:
                self.delete_item(conversation_id, item.id)
                deleted_count += 1
            except Exception:
                pass  # Continue even if deletion fails

        return deleted_count

    def chat(
        self,
        conversation_id: str,
        message: str,
        model: str = "gpt-5-mini",
        auto_save: bool = True,
        **kwargs
    ) -> str:
        """
        Send a message and get a response in one call.

        Args:
            conversation_id: The conversation ID
            message: User message
            model: Model to use
            auto_save: Automatically save assistant response to conversation
            **kwargs: Additional parameters for response generation

        Returns:
            Assistant's response text

        Example:
            >>> client = ConversationClient()
            >>> conv_id = client.create()
            >>> reply = client.chat(conv_id, "What is Python?")
            >>> print(reply)
        """
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)

        # Add user message
        self.add_message(conversation_id, message, role="user")

        # Generate response using conversation context
        response = client.responses.create(
            model=model,
            conversation_id=conversation_id,
            **kwargs
        )

        response_text = response.output_text

        # Optionally save assistant response
        if auto_save:
            self.add_message(conversation_id, response_text, role="assistant")

        return response_text

    async def achat(
        self,
        conversation_id: str,
        message: str,
        model: str = "gpt-5-mini",
        auto_save: bool = True,
        **kwargs
    ) -> str:
        """Async version of chat."""
        return self.chat(
            conversation_id=conversation_id,
            message=message,
            model=model,
            auto_save=auto_save,
            **kwargs
        )
