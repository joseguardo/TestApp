"""Weaviate Data - CRUD operations for data objects."""
from typing import Optional, List, Dict, Any, Union
from uuid import UUID

from .foundation import WeaviateFoundation


class WeaviateData(WeaviateFoundation):
    """
    Data operations for Weaviate.

    Handles object insertion, updates, deletion, and retrieval.
    Supports both single and batch operations, with multi-tenancy.
    """

    def insert(
        self,
        collection_name: str,
        properties: Dict[str, Any],
        uuid: Optional[Union[str, UUID]] = None,
        vector: Optional[List[float]] = None,
        tenant: Optional[str] = None
    ) -> str:
        """
        Insert a single object into a collection.

        Args:
            collection_name: Name of the collection
            properties: Object properties as key-value pairs
            uuid: Optional UUID for the object
            vector: Optional vector embedding
            tenant: Tenant name for multi-tenancy

        Returns:
            UUID of the inserted object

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
            object_uuid = collection.data.insert(
                properties=properties,
                uuid=uuid,
                vector=vector
            )
            return str(object_uuid)
        except Exception as e:
            raise ValueError(f"Failed to insert object: {str(e)}")

    def insert_many(
        self,
        collection_name: str,
        objects: List[Dict[str, Any]],
        tenant: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Insert multiple objects in batch.

        Args:
            collection_name: Name of the collection
            objects: List of objects with 'properties', optional 'uuid', 'vector'
            tenant: Tenant name for multi-tenancy

        Returns:
            Dictionary with insertion results and statistics

        Raises:
            ValueError: If collection doesn't exist or objects invalid
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        if not objects:
            raise ValueError("Objects list cannot be empty")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            with collection.batch.dynamic() as batch:
                for obj in objects:
                    batch.add_object(
                        properties=obj.get("properties"),
                        uuid=obj.get("uuid"),
                        vector=obj.get("vector")
                    )

            failed_objects = collection.batch.failed_objects
            failed_count = len(failed_objects) if failed_objects else 0

            return {
                "total": len(objects),
                "successful": len(objects) - failed_count,
                "failed": failed_count,
                "failed_objects": failed_objects
            }
        except Exception as e:
            raise ValueError(f"Failed to insert objects: {str(e)}")

    def update(
        self,
        collection_name: str,
        uuid: Union[str, UUID],
        properties: Dict[str, Any],
        vector: Optional[List[float]] = None,
        tenant: Optional[str] = None
    ) -> None:
        """
        Update an existing object.

        Args:
            collection_name: Name of the collection
            uuid: UUID of the object to update
            properties: Updated properties
            vector: Optional updated vector
            tenant: Tenant name for multi-tenancy

        Raises:
            ValueError: If collection or object doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            collection.data.update(
                uuid=uuid,
                properties=properties,
                vector=vector
            )
        except Exception as e:
            raise ValueError(f"Failed to update object: {str(e)}")

    def delete(
        self,
        collection_name: str,
        uuid: Union[str, UUID],
        tenant: Optional[str] = None
    ) -> None:
        """
        Delete an object by UUID.

        Args:
            collection_name: Name of the collection
            uuid: UUID of the object to delete
            tenant: Tenant name for multi-tenancy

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
            collection.data.delete_by_id(uuid)
        except Exception as e:
            raise ValueError(f"Failed to delete object: {str(e)}")

    def delete_many(
        self,
        collection_name: str,
        where: Dict[str, Any],
        tenant: Optional[str] = None
    ) -> Dict[str, int]:
        """
        Delete multiple objects matching a filter.

        Args:
            collection_name: Name of the collection
            where: Filter condition for deletion
            tenant: Tenant name for multi-tenancy

        Returns:
            Dictionary with deletion statistics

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
            result = collection.data.delete_many(where=where)
            return {
                "successful": result.successful,
                "failed": result.failed
            }
        except Exception as e:
            raise ValueError(f"Failed to delete objects: {str(e)}")

    def get_by_id(
        self,
        collection_name: str,
        uuid: Union[str, UUID],
        tenant: Optional[str] = None,
        include_vector: bool = False
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve an object by UUID.

        Args:
            collection_name: Name of the collection
            uuid: UUID of the object
            tenant: Tenant name for multi-tenancy
            include_vector: Whether to include the vector in response

        Returns:
            Object data with properties and metadata, or None if not found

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
            obj = collection.query.fetch_object_by_id(
                uuid=uuid,
                include_vector=include_vector
            )

            if obj is None:
                return None

            result = {
                "uuid": str(obj.uuid),
                "properties": obj.properties,
                "metadata": {
                    "creation_time": obj.metadata.creation_time if hasattr(obj.metadata, 'creation_time') else None,
                    "last_update_time": obj.metadata.last_update_time if hasattr(obj.metadata, 'last_update_time') else None
                }
            }

            if include_vector and obj.vector:
                result["vector"] = obj.vector

            return result
        except Exception as e:
            raise ValueError(f"Failed to get object: {str(e)}")

    def replace(
        self,
        collection_name: str,
        uuid: Union[str, UUID],
        properties: Dict[str, Any],
        vector: Optional[List[float]] = None,
        tenant: Optional[str] = None
    ) -> None:
        """
        Replace an object entirely (all properties).

        Args:
            collection_name: Name of the collection
            uuid: UUID of the object to replace
            properties: Complete new properties
            vector: Optional new vector
            tenant: Tenant name for multi-tenancy

        Raises:
            ValueError: If collection or object doesn't exist
            ConnectionError: If not connected
        """
        client = self.get_client()

        if not client.collections.exists(collection_name):
            raise ValueError(f"Collection '{collection_name}' does not exist")

        collection = client.collections.get(collection_name)

        if tenant:
            collection = collection.with_tenant(tenant)

        try:
            collection.data.replace(
                uuid=uuid,
                properties=properties,
                vector=vector
            )
        except Exception as e:
            raise ValueError(f"Failed to replace object: {str(e)}")

    def exists(
        self,
        collection_name: str,
        uuid: Union[str, UUID],
        tenant: Optional[str] = None
    ) -> bool:
        """
        Check if an object exists by UUID.

        Args:
            collection_name: Name of the collection
            uuid: UUID of the object
            tenant: Tenant name for multi-tenancy

        Returns:
            True if object exists, False otherwise

        Raises:
            ValueError: If collection doesn't exist
            ConnectionError: If not connected
        """
        result = self.get_by_id(collection_name, uuid, tenant)
        return result is not None
