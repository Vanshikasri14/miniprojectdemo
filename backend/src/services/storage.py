"""Storage service for artifact management."""

import io
import os
from abc import ABC, abstractmethod
from typing import Any, Optional

import joblib
import pandas as pd

from src.config import settings


class StorageService(ABC):
    """Abstract base class for storage services."""

    @abstractmethod
    async def save_dataframe(self, df: pd.DataFrame, run_id: str, filename: str) -> str:
        """Save DataFrame to storage."""
        pass

    @abstractmethod
    async def load_dataframe(self, uri: str) -> pd.DataFrame:
        """Load DataFrame from storage."""
        pass

    @abstractmethod
    async def save_model(self, model: Any, run_id: str, filename: str = "model.pkl") -> str:
        """Save model to storage."""
        pass

    @abstractmethod
    async def load_model(self, uri: str) -> Any:
        """Load model from storage."""
        pass

    @abstractmethod
    async def save_transformer(
        self, transformer: Any, run_id: str, filename: str = "transformer.joblib"
    ) -> str:
        """Save transformer to storage."""
        pass

    @abstractmethod
    async def load_transformer(self, uri: str) -> Any:
        """Load transformer from storage."""
        pass

    @abstractmethod
    async def save_text(self, text: str, run_id: str, filename: str) -> str:
        """Save text file to storage."""
        pass

    @abstractmethod
    async def load_text(self, uri: str) -> str:
        """Load text file from storage."""
        pass

    @abstractmethod
    async def save_bytes(self, data: bytes, run_id: str, filename: str) -> str:
        """Save bytes to storage."""
        pass

    @abstractmethod
    async def load_bytes(self, uri: str) -> bytes:
        """Load bytes from storage."""
        pass

    @abstractmethod
    async def delete(self, uri: str) -> bool:
        """Delete file from storage."""
        pass

    @abstractmethod
    async def exists(self, uri: str) -> bool:
        """Check if file exists in storage."""
        pass


class AzureStorageService(StorageService):
    """Azure Blob Storage implementation."""

    def __init__(self) -> None:
        """Initialize Azure Blob Storage client."""
        from azure.identity import DefaultAzureCredential
        from azure.storage.blob import BlobServiceClient

        account_url = f"https://{settings.AZURE_STORAGE_ACCOUNT}.blob.core.windows.net"
        
        # Use managed identity in production, storage key for development
        if settings.AZURE_STORAGE_KEY:
            self.blob_service_client = BlobServiceClient(
                account_url=account_url, credential=settings.AZURE_STORAGE_KEY
            )
        else:
            credential = DefaultAzureCredential()
            self.blob_service_client = BlobServiceClient(
                account_url=account_url, credential=credential
            )

        self.container_name = settings.AZURE_STORAGE_CONTAINER

    def _get_blob_name(self, run_id: str, filename: str) -> str:
        """Generate blob name from run_id and filename."""
        return f"{run_id}/{filename}"

    def _parse_uri(self, uri: str) -> tuple[str, str]:
        """Parse Azure URI to extract container and blob name."""
        # URI format: azure://container/run_id/filename
        parts = uri.replace("azure://", "").split("/", 1)
        container = parts[0]
        blob_name = parts[1] if len(parts) > 1 else ""
        return container, blob_name

    async def save_dataframe(self, df: pd.DataFrame, run_id: str, filename: str) -> str:
        """Save DataFrame to Azure Blob Storage as parquet."""
        blob_name = self._get_blob_name(run_id, filename)
        blob_client = self.blob_service_client.get_blob_client(
            container=self.container_name, blob=blob_name
        )

        # Convert to parquet bytes
        buffer = io.BytesIO()
        df.to_parquet(buffer, index=False)
        buffer.seek(0)

        # Upload
        await blob_client.upload_blob(buffer, overwrite=True)

        return f"azure://{self.container_name}/{blob_name}"

    async def load_dataframe(self, uri: str) -> pd.DataFrame:
        """Load DataFrame from Azure Blob Storage."""
        container, blob_name = self._parse_uri(uri)
        blob_client = self.blob_service_client.get_blob_client(
            container=container, blob=blob_name
        )

        # Download and read
        stream = io.BytesIO()
        download_stream = await blob_client.download_blob()
        stream.write(await download_stream.readall())
        stream.seek(0)

        return pd.read_parquet(stream)

    async def save_model(self, model: Any, run_id: str, filename: str = "model.pkl") -> str:
        """Save model to Azure Blob Storage."""
        blob_name = self._get_blob_name(run_id, filename)
        blob_client = self.blob_service_client.get_blob_client(
            container=self.container_name, blob=blob_name
        )

        # Serialize model
        buffer = io.BytesIO()
        joblib.dump(model, buffer)
        buffer.seek(0)

        # Upload
        await blob_client.upload_blob(buffer, overwrite=True)

        return f"azure://{self.container_name}/{blob_name}"

    async def load_model(self, uri: str) -> Any:
        """Load model from Azure Blob Storage."""
        container, blob_name = self._parse_uri(uri)
        blob_client = self.blob_service_client.get_blob_client(
            container=container, blob=blob_name
        )

        # Download and deserialize
        stream = io.BytesIO()
        download_stream = await blob_client.download_blob()
        stream.write(await download_stream.readall())
        stream.seek(0)

        return joblib.load(stream)

    async def save_transformer(
        self, transformer: Any, run_id: str, filename: str = "transformer.joblib"
    ) -> str:
        """Save transformer to Azure Blob Storage."""
        return await self.save_model(transformer, run_id, filename)

    async def load_transformer(self, uri: str) -> Any:
        """Load transformer from Azure Blob Storage."""
        return await self.load_model(uri)

    async def save_text(self, text: str, run_id: str, filename: str) -> str:
        """Save text file to Azure Blob Storage."""
        blob_name = self._get_blob_name(run_id, filename)
        blob_client = self.blob_service_client.get_blob_client(
            container=self.container_name, blob=blob_name
        )

        # Upload text
        await blob_client.upload_blob(text.encode("utf-8"), overwrite=True)

        return f"azure://{self.container_name}/{blob_name}"

    async def load_text(self, uri: str) -> str:
        """Load text file from Azure Blob Storage."""
        container, blob_name = self._parse_uri(uri)
        blob_client = self.blob_service_client.get_blob_client(
            container=container, blob=blob_name
        )

        # Download text
        download_stream = await blob_client.download_blob()
        content = await download_stream.readall()

        return content.decode("utf-8")

    async def save_bytes(self, data: bytes, run_id: str, filename: str) -> str:
        """Save bytes to Azure Blob Storage."""
        blob_name = self._get_blob_name(run_id, filename)
        blob_client = self.blob_service_client.get_blob_client(
            container=self.container_name, blob=blob_name
        )

        # Upload bytes
        await blob_client.upload_blob(data, overwrite=True)

        return f"azure://{self.container_name}/{blob_name}"

    async def load_bytes(self, uri: str) -> bytes:
        """Load bytes from Azure Blob Storage."""
        container, blob_name = self._parse_uri(uri)
        blob_client = self.blob_service_client.get_blob_client(
            container=container, blob=blob_name
        )

        # Download bytes
        download_stream = await blob_client.download_blob()
        return await download_stream.readall()

    async def delete(self, uri: str) -> bool:
        """Delete file from Azure Blob Storage."""
        try:
            container, blob_name = self._parse_uri(uri)
            blob_client = self.blob_service_client.get_blob_client(
                container=container, blob=blob_name
            )
            await blob_client.delete_blob()
            return True
        except Exception as e:
            print(f"Failed to delete {uri}: {e}")
            return False

    async def exists(self, uri: str) -> bool:
        """Check if file exists in Azure Blob Storage."""
        try:
            container, blob_name = self._parse_uri(uri)
            blob_client = self.blob_service_client.get_blob_client(
                container=container, blob=blob_name
            )
            return await blob_client.exists()
        except Exception:
            return False



class MinIOStorageService(StorageService):
    """MinIO Storage implementation for local development."""

    def __init__(self) -> None:
        """Initialize MinIO client."""
        from minio import Minio

        self.client = Minio(
            settings.STORAGE_ENDPOINT,
            access_key=settings.STORAGE_ACCESS_KEY,
            secret_key=settings.STORAGE_SECRET_KEY,
            secure=settings.STORAGE_SECURE,
        )
        self.bucket_name = settings.STORAGE_BUCKET

        # Ensure bucket exists
        if not self.client.bucket_exists(self.bucket_name):
            self.client.make_bucket(self.bucket_name)

    def _get_object_name(self, run_id: str, filename: str) -> str:
        """Generate object name from run_id and filename."""
        return f"{run_id}/{filename}"

    def _parse_uri(self, uri: str) -> tuple[str, str]:
        """Parse MinIO URI to extract bucket and object name."""
        # URI format: minio://bucket/run_id/filename
        parts = uri.replace("minio://", "").split("/", 1)
        bucket = parts[0]
        object_name = parts[1] if len(parts) > 1 else ""
        return bucket, object_name

    async def save_dataframe(self, df: pd.DataFrame, run_id: str, filename: str) -> str:
        """Save DataFrame to MinIO as parquet."""
        object_name = self._get_object_name(run_id, filename)

        # Convert to parquet bytes
        buffer = io.BytesIO()
        df.to_parquet(buffer, index=False)
        buffer.seek(0)

        # Upload
        self.client.put_object(
            self.bucket_name,
            object_name,
            buffer,
            length=buffer.getbuffer().nbytes,
            content_type="application/octet-stream",
        )

        return f"minio://{self.bucket_name}/{object_name}"

    async def load_dataframe(self, uri: str) -> pd.DataFrame:
        """Load DataFrame from MinIO."""
        bucket, object_name = self._parse_uri(uri)

        # Download and read
        response = self.client.get_object(bucket, object_name)
        stream = io.BytesIO(response.read())
        response.close()
        response.release_conn()

        return pd.read_parquet(stream)

    async def save_model(self, model: Any, run_id: str, filename: str = "model.pkl") -> str:
        """Save model to MinIO."""
        object_name = self._get_object_name(run_id, filename)

        # Serialize model
        buffer = io.BytesIO()
        joblib.dump(model, buffer)
        buffer.seek(0)

        # Upload
        self.client.put_object(
            self.bucket_name,
            object_name,
            buffer,
            length=buffer.getbuffer().nbytes,
            content_type="application/octet-stream",
        )

        return f"minio://{self.bucket_name}/{object_name}"

    async def load_model(self, uri: str) -> Any:
        """Load model from MinIO."""
        bucket, object_name = self._parse_uri(uri)

        # Download and deserialize
        response = self.client.get_object(bucket, object_name)
        stream = io.BytesIO(response.read())
        response.close()
        response.release_conn()

        return joblib.load(stream)

    async def save_transformer(
        self, transformer: Any, run_id: str, filename: str = "transformer.joblib"
    ) -> str:
        """Save transformer to MinIO."""
        return await self.save_model(transformer, run_id, filename)

    async def load_transformer(self, uri: str) -> Any:
        """Load transformer from MinIO."""
        return await self.load_model(uri)

    async def save_text(self, text: str, run_id: str, filename: str) -> str:
        """Save text file to MinIO."""
        object_name = self._get_object_name(run_id, filename)

        # Upload text
        data = text.encode("utf-8")
        buffer = io.BytesIO(data)

        self.client.put_object(
            self.bucket_name,
            object_name,
            buffer,
            length=len(data),
            content_type="text/plain",
        )

        return f"minio://{self.bucket_name}/{object_name}"

    async def load_text(self, uri: str) -> str:
        """Load text file from MinIO."""
        bucket, object_name = self._parse_uri(uri)

        # Download text
        response = self.client.get_object(bucket, object_name)
        content = response.read()
        response.close()
        response.release_conn()

        return content.decode("utf-8")

    async def save_bytes(self, data: bytes, run_id: str, filename: str) -> str:
        """Save bytes to MinIO."""
        object_name = self._get_object_name(run_id, filename)

        # Upload bytes
        buffer = io.BytesIO(data)

        self.client.put_object(
            self.bucket_name,
            object_name,
            buffer,
            length=len(data),
            content_type="application/octet-stream",
        )

        return f"minio://{self.bucket_name}/{object_name}"

    async def load_bytes(self, uri: str) -> bytes:
        """Load bytes from MinIO."""
        bucket, object_name = self._parse_uri(uri)

        # Download bytes
        response = self.client.get_object(bucket, object_name)
        content = response.read()
        response.close()
        response.release_conn()

        return content

    async def delete(self, uri: str) -> bool:
        """Delete file from MinIO."""
        try:
            bucket, object_name = self._parse_uri(uri)
            self.client.remove_object(bucket, object_name)
            return True
        except Exception as e:
            print(f"Failed to delete {uri}: {e}")
            return False

    async def exists(self, uri: str) -> bool:
        """Check if file exists in MinIO."""
        try:
            bucket, object_name = self._parse_uri(uri)
            self.client.stat_object(bucket, object_name)
            return True
        except Exception:
            return False


# Storage factory
def get_storage_service() -> StorageService:
    """
    Get storage service based on configuration.
    
    Returns:
        StorageService: Configured storage service instance
    """
    if settings.STORAGE_TYPE == "azure":
        return AzureStorageService()
    elif settings.STORAGE_TYPE == "minio":
        return MinIOStorageService()
    else:
        raise ValueError(f"Unsupported storage type: {settings.STORAGE_TYPE}")


# Global storage instance
storage = get_storage_service()
