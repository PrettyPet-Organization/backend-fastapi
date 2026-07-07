import io
import uuid

from minio import Minio
from minio.error import S3Error

from app.core.config import settings

_client: Minio | None = None


def get_client() -> Minio:
    global _client
    if _client is None:
        _client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_root_user,
            secret_key=settings.minio_root_password,
            secure=settings.minio_secure,
        )
    return _client


def ensure_bucket() -> None:
    client = get_client()
    try:
        if not client.bucket_exists(settings.minio_bucket):
            client.make_bucket(settings.minio_bucket)
    except S3Error:
        # Bucket creation can race; ignore if it already exists.
        pass


def upload_file(
    *, data: bytes, content_type: str, prefix: str, filename: str
) -> str:
    """Upload bytes to object storage and return a public URL."""
    ensure_bucket()
    client = get_client()
    ext = filename.rsplit(".", 1)[-1] if "." in filename else "bin"
    object_name = f"{prefix}/{uuid.uuid4().hex}.{ext}"
    client.put_object(
        settings.minio_bucket,
        object_name,
        io.BytesIO(data),
        length=len(data),
        content_type=content_type,
    )
    return f"{settings.minio_public_url}/{settings.minio_bucket}/{object_name}"
