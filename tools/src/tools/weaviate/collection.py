"""Weaviate Collection - Schema and collection management."""
from typing import Optional, List, Dict, Any
from weaviate.classes.config import Configure, Property, DataType

from .foundation import WeaviateFoundation


class WeaviateCollection(WeaviateFoundation):
    """
    Collection management for Weaviate.

    Handles collection creation, schema management, and multi-tenancy setup.
    Inherits connection management from WeaviateFoundation.
    """

    def create_collection(
        self,
        name: str,
        properties: Optional[List[Dict[str, Any]]] = None,
        description: Optional[str] = None,
        vectorizer_config: Optional[str] = "text2vec-openai",
        enable_multi_tenancy: bool = False
    ) -> None:
        """
        Create a new collection with schema.

        Args:
            name: Collection name (must start with uppercase)
            properties: List of property definitions
            description: Collection description
            vectorizer_config: Vectorizer to use (default: text2vec-openai)
            enable_multi_tenancy: Enable multi-tenancy for client isolation

        Raises:
            ValueError: If collection already exists or invalid parameters
            ConnectionError: If not connected
        """
        client = self.get_client()

        if client.collections.exists(name):
            raise ValueError(f"Collection '{name}' already exists")

        # Convert property dicts to Property objects
        property_objects = []
        if properties:
            for prop in properties:
                property_objects.append(
                    Property(
                        name=prop.get("name"),
                        data_type=prop.get("data_type", DataType.TEXT),
                        description=prop.get("description"),
                        skip_vectorization=prop.get("skip_vectorization", False),
                        index_filterable=prop.get("index_filterable", True),
                        index_searchable=prop.get("index_searchable", True)
                    )
                )

        # Configure vectorizer
        vector_config = None
        if vectorizer_config == "text2vec-openai":
            vector_config = Configure.Vectorizer.text2vec_openai()
        elif vectorizer_config == "text2vec-cohere":
            vector_config = Configure.Vectorizer.text2vec_cohere()
        elif vectorizer_config is None:
            vector_config = Configure.Vectorizer.none()

        # Create collection
        try:
            client.collections.create(
                name=name,
                description=description,
                vectorizer_config=vector_config,
                properties=property_objects if property_objects else None,
                multi_tenancy_config=Configure.multi_tenancy(enabled=enable_multi_tenancy) if enable_multi_tenancy else None
            )
        except Exception as e:
            raise ValueError(f"Failed to create collection: {str(e)}")

    def delete_collection(self, name: str) -> None:
        """
        Delete a collection.

        Args:
            name: Collection name to delete

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(name):
            raise ValueError(f"Collection '{name}' does not exist")

        try:
            client.collections.delete(name)
        except Exception as e:
            raise ValueError(f"Failed to delete collection: {str(e)}")

    def collection_exists(self, name: str) -> bool:
        """
        Check if a collection exists.

        Args:
            name: Collection name

        Returns:
            True if collection exists, False otherwise

        Raises:
            ConnectionError: If not connected
        """
        client = self.get_client()
        return client.collections.exists(name)

    def get_collection_config(self, name: str) -> Any:
        """
        Get collection configuration.

        Args:
            name: Collection name

        Returns:
            Collection configuration object

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(name):
            raise ValueError(f"Collection '{name}' does not exist")

        collection = client.collections.get(name)
        return collection.config.get()

    def add_property(
        self,
        collection_name: str,
        property_name: str,
        data_type: DataType = DataType.TEXT,
        description: Optional[str] = None,
        skip_vectorization: bool = False
    ) -> None:
        """
        Add a property to an existing collection.

        Args:
            collection_name: Name of the collection
            property_name: Name of the property to add
            data_type: Data type of the property
            description: Property description
            skip_vectorization: Whether to skip vectorization for this property

        Raises:
            ValueError: If collection doesn't exist or property already exists
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        try:
            collection.config.add_property(
                Property(
                    name=property_name,
                    data_type=data_type,
                    description=description,
                    skip_vectorization=skip_vectorization
                )
            )
        except Exception as e:
            raise ValueError(f"Failed to add property: {str(e)}")

    def create_tenant(self, collection_name: str, tenant_name: str) -> None:
        """
        Create a tenant in a multi-tenancy enabled collection.

        Args:
            collection_name: Name of the collection
            tenant_name: Name of the tenant to create

        Raises:
            ValueError: If collection doesn't exist or multi-tenancy not enabled
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        try:
            collection.tenants.create(tenant_name)
        except Exception as e:
            raise ValueError(f"Failed to create tenant: {str(e)}")

    def delete_tenant(self, collection_name: str, tenant_name: str) -> None:
        """
        Delete a tenant from a multi-tenancy enabled collection.

        Args:
            collection_name: Name of the collection
            tenant_name: Name of the tenant to delete

        Raises:
            ValueError: If collection or tenant doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        try:
            collection.tenants.remove(tenant_name)
        except Exception as e:
            raise ValueError(f"Failed to delete tenant: {str(e)}")

    def tenant_exists(self, collection_name: str, tenant_name: str) -> bool:
        """
        Check if a tenant exists in a collection.

        Args:
            collection_name: Name of the collection
            tenant_name: Name of the tenant

        Returns:
            True if tenant exists, False otherwise

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        try:
            tenants = collection.tenants.get()
            return tenant_name in [t.name for t in tenants]
        except Exception:
            return False

    def ensure_collection(
        self,
        name: str,
        properties: Optional[List[Dict[str, Any]]] = None,
        description: Optional[str] = None,
        vectorizer_config: Optional[str] = "text2vec-openai",
        enable_multi_tenancy: bool = False
    ) -> bool:
        """
        Ensure a collection exists, create if it doesn't.

        Args:
            name: Collection name
            properties: List of property definitions
            description: Collection description
            vectorizer_config: Vectorizer to use
            enable_multi_tenancy: Enable multi-tenancy

        Returns:
            True if collection was created, False if already existed

        Raises:
            ConnectionError: If not connected
        """
        if self.collection_exists(name):
            return False

        self.create_collection(
            name=name,
            properties=properties,
            description=description,
            vectorizer_config=vectorizer_config,
            enable_multi_tenancy=enable_multi_tenancy
        )
        return True

    def ensure_tenant(self, collection_name: str, tenant_name: str) -> bool:
        """
        Ensure a tenant exists, create if it doesn't.

        Args:
            collection_name: Name of the collection
            tenant_name: Name of the tenant

        Returns:
            True if tenant was created, False if already existed

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        if self.tenant_exists(collection_name, tenant_name):
            return False

        self.create_tenant(collection_name, tenant_name)
        return True
