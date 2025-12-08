"""Weaviate Search - Search and RAG operations."""
from typing import Optional, List, Dict, Any, Union
from weaviate.classes.query import MetadataQuery, Filter, QueryReference, Move, HybridFusion

from .foundation import WeaviateFoundation


class WeaviateSearch(WeaviateFoundation):
    """
    Search and retrieval operations for Weaviate.

    Handles vector search, keyword search, hybrid search, and RAG operations.
    Supports filtering, pagination, and multi-tenancy.
    """

    def fetch_objects(
        self,
        collection_name: str,
        limit: Optional[int] = 10,
        offset: Optional[int] = None,
        filters: Optional[Any] = None,
        return_properties: Optional[List[str]] = None,
        include_vector: bool = False,
        tenant: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch objects from a collection.

        Args:
            collection_name: Name of the collection
            limit: Maximum number of objects to return
            offset: Number of objects to skip
            filters: Filter conditions
            return_properties: Specific properties to return
            include_vector: Whether to include vectors
            tenant: Tenant name for multi-tenancy

        Returns:
            List of objects with properties and metadata

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            response = collection.query.fetch_objects(
                limit=limit,
                offset=offset,
                filters=filters,
                return_properties=return_properties,
                include_vector=include_vector
            )

            return self._format_response(response.objects, include_vector)
        except Exception as e:
            raise ValueError(f"Failed to fetch objects: {str(e)}")

    def vector_search(
        self,
        collection_name: str,
        query: Optional[str] = None,
        vector: Optional[List[float]] = None,
        limit: int = 10,
        offset: Optional[int] = None,
        distance: Optional[float] = None,
        filters: Optional[Any] = None,
        return_properties: Optional[List[str]] = None,
        include_vector: bool = False,
        tenant: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search.

        Args:
            collection_name: Name of the collection
            query: Text query (uses vectorizer)
            vector: Direct vector for search
            limit: Maximum number of results
            offset: Number of results to skip
            distance: Maximum distance threshold
            filters: Filter conditions
            return_properties: Specific properties to return
            include_vector: Whether to include vectors
            tenant: Tenant name for multi-tenancy

        Returns:
            List of objects with properties, metadata, and distance

        Raises:
            ValueError: If collection doesn't exist or invalid parameters
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        if query is None and vector is None:
            raise ValueError("Either query or vector must be provided")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            if query:
                response = collection.query.near_text(
                    query=query,
                    limit=limit,
                    offset=offset,
                    distance=distance,
                    filters=filters,
                    return_properties=return_properties,
                    return_metadata=MetadataQuery(distance=True),
                    include_vector=include_vector
                )
            else:
                response = collection.query.near_vector(
                    near_vector=vector,
                    limit=limit,
                    offset=offset,
                    distance=distance,
                    filters=filters,
                    return_properties=return_properties,
                    return_metadata=MetadataQuery(distance=True),
                    include_vector=include_vector
                )

            return self._format_response(response.objects, include_vector, include_distance=True)
        except Exception as e:
            raise ValueError(f"Failed to perform vector search: {str(e)}")

    def keyword_search(
        self,
        collection_name: str,
        query: str,
        limit: int = 10,
        offset: Optional[int] = None,
        filters: Optional[Any] = None,
        query_properties: Optional[List[str]] = None,
        return_properties: Optional[List[str]] = None,
        include_vector: bool = False,
        tenant: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform BM25 keyword search.

        Args:
            collection_name: Name of the collection
            query: Keyword query
            limit: Maximum number of results
            offset: Number of results to skip
            filters: Filter conditions
            query_properties: Properties to search in
            return_properties: Specific properties to return
            include_vector: Whether to include vectors
            tenant: Tenant name for multi-tenancy

        Returns:
            List of objects with properties, metadata, and score

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            response = collection.query.bm25(
                query=query,
                limit=limit,
                offset=offset,
                filters=filters,
                query_properties=query_properties,
                return_properties=return_properties,
                return_metadata=MetadataQuery(score=True),
                include_vector=include_vector
            )

            return self._format_response(response.objects, include_vector, include_score=True)
        except Exception as e:
            raise ValueError(f"Failed to perform keyword search: {str(e)}")

    def hybrid_search(
        self,
        collection_name: str,
        query: str,
        alpha: float = 0.5,
        limit: int = 10,
        offset: Optional[int] = None,
        filters: Optional[Any] = None,
        query_properties: Optional[List[str]] = None,
        return_properties: Optional[List[str]] = None,
        fusion_type: Optional[HybridFusion] = None,
        include_vector: bool = False,
        tenant: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search (vector + keyword).

        Args:
            collection_name: Name of the collection
            query: Search query
            alpha: Balance between keyword (0) and vector (1) search
            limit: Maximum number of results
            offset: Number of results to skip
            filters: Filter conditions
            query_properties: Properties to search in
            return_properties: Specific properties to return
            fusion_type: Method for combining results
            include_vector: Whether to include vectors
            tenant: Tenant name for multi-tenancy

        Returns:
            List of objects with properties, metadata, and score

        Raises:
            ValueError: If collection doesn't exist or invalid alpha
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        if not 0 <= alpha <= 1:
            raise ValueError("Alpha must be between 0 and 1")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            response = collection.query.hybrid(
                query=query,
                alpha=alpha,
                limit=limit,
                offset=offset,
                filters=filters,
                query_properties=query_properties,
                return_properties=return_properties,
                fusion_type=fusion_type,
                return_metadata=MetadataQuery(score=True, explain_score=True),
                include_vector=include_vector
            )

            return self._format_response(response.objects, include_vector, include_score=True)
        except Exception as e:
            raise ValueError(f"Failed to perform hybrid search: {str(e)}")

    def rag_query(
        self,
        collection_name: str,
        query: str,
        prompt: str,
        search_type: str = "hybrid",
        alpha: float = 0.5,
        limit: int = 5,
        filters: Optional[Any] = None,
        return_properties: Optional[List[str]] = None,
        tenant: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Perform RAG (Retrieval Augmented Generation) query.

        Args:
            collection_name: Name of the collection
            query: Search query
            prompt: Generation prompt template
            search_type: Type of search ('vector', 'keyword', 'hybrid')
            alpha: Balance for hybrid search
            limit: Number of context objects
            filters: Filter conditions
            return_properties: Specific properties to return
            tenant: Tenant name for multi-tenancy

        Returns:
            Dictionary with generated text and source objects

        Raises:
            ValueError: If collection doesn't exist or invalid search_type
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        if search_type not in ["vector", "keyword", "hybrid"]:
            raise ValueError("search_type must be 'vector', 'keyword', or 'hybrid'")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            if search_type == "vector":
                response = collection.generate.near_text(
                    query=query,
                    limit=limit,
                    filters=filters,
                    return_properties=return_properties,
                    grouped_task=prompt
                )
            elif search_type == "keyword":
                response = collection.generate.bm25(
                    query=query,
                    limit=limit,
                    filters=filters,
                    query_properties=None,
                    return_properties=return_properties,
                    grouped_task=prompt
                )
            else:  # hybrid
                response = collection.generate.hybrid(
                    query=query,
                    alpha=alpha,
                    limit=limit,
                    filters=filters,
                    return_properties=return_properties,
                    grouped_task=prompt
                )

            return {
                "generated_text": response.generated,
                "objects": self._format_response(response.objects, include_vector=False)
            }
        except Exception as e:
            raise ValueError(f"Failed to perform RAG query: {str(e)}")

    def create_filter(
        self,
        property_name: str,
        operator: str,
        value: Any
    ) -> Filter:
        """
        Create a filter for queries.

        Args:
            property_name: Name of the property to filter on
            operator: Filter operator ('equal', 'not_equal', 'greater_than',
                     'greater_or_equal', 'less_than', 'less_or_equal', 'like', 'contains_any', 'contains_all')
            value: Value to compare against

        Returns:
            Filter object

        Raises:
            ValueError: If invalid operator
        """
        filter_by_prop = Filter.by_property(property_name)

        operator_map = {
            "equal": filter_by_prop.equal,
            "not_equal": filter_by_prop.not_equal,
            "greater_than": filter_by_prop.greater_than,
            "greater_or_equal": filter_by_prop.greater_or_equal,
            "less_than": filter_by_prop.less_than,
            "less_or_equal": filter_by_prop.less_or_equal,
            "like": filter_by_prop.like,
            "contains_any": filter_by_prop.contains_any,
            "contains_all": filter_by_prop.contains_all
        }

        if operator not in operator_map:
            raise ValueError(f"Invalid operator: {operator}")

        return operator_map[operator](value)

    def combine_filters(
        self,
        filters: List[Filter],
        operator: str = "and"
    ) -> Filter:
        """
        Combine multiple filters.

        Args:
            filters: List of Filter objects
            operator: Logical operator ('and', 'or')

        Returns:
            Combined Filter object

        Raises:
            ValueError: If invalid operator or empty filters
        """
        if not filters:
            raise ValueError("Filters list cannot be empty")

        if len(filters) == 1:
            return filters[0]

        if operator == "and":
            result = filters[0]
            for f in filters[1:]:
                result = result & f
            return result
        elif operator == "or":
            result = filters[0]
            for f in filters[1:]:
                result = result | f
            return result
        else:
            raise ValueError(f"Invalid operator: {operator}. Use 'and' or 'or'")

    def _format_response(
        self,
        objects: List[Any],
        include_vector: bool = False,
        include_distance: bool = False,
        include_score: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Format response objects into consistent structure.

        Args:
            objects: List of Weaviate objects
            include_vector: Whether to include vectors
            include_distance: Whether to include distance metadata
            include_score: Whether to include score metadata

        Returns:
            List of formatted object dictionaries
        """
        results = []

        for obj in objects:
            result = {
                "uuid": str(obj.uuid),
                "properties": obj.properties
            }

            if include_vector and obj.vector:
                result["vector"] = obj.vector

            if include_distance and hasattr(obj.metadata, 'distance'):
                result["distance"] = obj.metadata.distance

            if include_score and hasattr(obj.metadata, 'score'):
                result["score"] = obj.metadata.score
                if hasattr(obj.metadata, 'explain_score'):
                    result["explain_score"] = obj.metadata.explain_score

            results.append(result)

        return results
