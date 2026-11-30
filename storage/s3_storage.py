import hashlib
import hmac
from datetime import datetime
from typing import AsyncIterator, Optional
import httpx

from storage.base import StorageProvider, StoredFileMetadata


class S3StorageProvider(StorageProvider):
    """
    S3 and MinIO-compatible asynchronous storage provider.
    Communicates with object storage using HTTP REST requests and AWS SigV4 authentication.
    """

    def __init__(
        self,
        bucket_name: str,
        endpoint_url: Optional[str] = None,
        access_key_id: Optional[str] = None,
        secret_access_key: Optional[str] = None,
        region: str = "us-east-1",
        base_url_prefix: str = "/api/v1/storage",
    ):
        self.bucket_name = bucket_name
        self.endpoint_url = (endpoint_url or f"https://s3.{region}.amazonaws.com").rstrip("/")
        self.access_key_id = access_key_id
        self.secret_access_key = secret_access_key
        self.region = region
        self.base_url_prefix = base_url_prefix.rstrip("/")

    def _get_object_url(self, storage_key: str) -> str:
        clean_key = storage_key.strip("/\\").replace("\\", "/")
        if "amazonaws.com" in self.endpoint_url:
            return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{clean_key}"
        return f"{self.endpoint_url}/{self.bucket_name}/{clean_key}"

    def _sign_headers(self, method: str, path: str, payload_hash: str, headers: dict) -> dict:
        """
        Signs headers using standard AWS Signature Version 4 if credentials are provided.
        """
        if not self.access_key_id or not self.secret_access_key:
            return headers

        now = datetime.utcnow()
        amz_date = now.strftime("%Y%m%dT%H%M%SZ")
        datestamp = now.strftime("%Y%m%d")

        headers["x-amz-date"] = amz_date
        headers["x-amz-content-sha256"] = payload_hash

        canonical_headers = "".join([f"{k.lower()}:{v.strip()}\n" for k, v in sorted(headers.items())])
        signed_headers = ";".join([k.lower() for k in sorted(headers.keys())])

        canonical_request = f"{method}\n{path}\n\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
        request_hash = hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()

        credential_scope = f"{datestamp}/{self.region}/s3/aws4_request"
        string_to_sign = f"AWS4-HMAC-SHA256\n{amz_date}\n{credential_scope}\n{request_hash}"

        def sign(key: bytes, msg: str) -> bytes:
            return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()

        k_date = sign(f"AWS4{self.secret_access_key}".encode("utf-8"), datestamp)
        k_region = sign(k_date, self.region)
        k_service = sign(k_region, "s3")
        k_signing = sign(k_service, "aws4_request")
        signature = hmac.new(k_signing, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

        headers["Authorization"] = (
            f"AWS4-HMAC-SHA256 Credential={self.access_key_id}/{credential_scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}"
        )
        return headers

    async def save_stream(
        self,
        stream: AsyncIterator[bytes],
        destination_key: str,
        content_type: str,
        max_bytes: Optional[int] = None,
    ) -> StoredFileMetadata:
        clean_key = destination_key.strip("/\\").replace("\\", "/")
        url = self._get_object_url(clean_key)

        # Buffer data to calculate checksum and upload atomically
        chunks: list[bytes] = []
        total_bytes = 0
        sha256 = hashlib.sha256()

        async for chunk in stream:
            if chunk:
                if max_bytes and total_bytes + len(chunk) > max_bytes:
                    allowed = max_bytes - total_bytes
                    if allowed > 0:
                        chunk = chunk[:allowed]
                        chunks.append(chunk)
                        sha256.update(chunk)
                        total_bytes += len(chunk)
                    break
                chunks.append(chunk)
                sha256.update(chunk)
                total_bytes += len(chunk)

        if total_bytes == 0:
            raise ValueError(f"Uploaded stream for {destination_key} was empty.")

        body = b"".join(chunks)
        payload_hash = sha256.hexdigest()

        headers = {
            "Content-Type": content_type,
            "Content-Length": str(total_bytes),
        }
        signed_headers = self._sign_headers("PUT", f"/{self.bucket_name}/{clean_key}", payload_hash, headers)

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.put(url, content=body, headers=signed_headers)
            if resp.status_code not in (200, 201, 204):
                raise IOError(f"S3 upload failed: HTTP {resp.status_code} - {resp.text}")

        return StoredFileMetadata(
            storage_key=destination_key,
            file_size_bytes=total_bytes,
            content_type=content_type,
            checksum_sha256=payload_hash,
        )

    async def get_stream(self, storage_key: str) -> AsyncIterator[bytes]:
        clean_key = storage_key.strip("/\\").replace("\\", "/")
        url = self._get_object_url(clean_key)
        headers = self._sign_headers("GET", f"/{self.bucket_name}/{clean_key}", "UNSIGNED-PAYLOAD", {})

        client = httpx.AsyncClient(timeout=60.0)
        try:
            req = client.build_request("GET", url, headers=headers)
            resp = await client.send(req, stream=True)
            if resp.status_code == 404:
                await resp.aclose()
                await client.aclose()
                raise FileNotFoundError(f"S3 object not found: {storage_key}")
            if resp.status_code not in (200, 206):
                await resp.aclose()
                await client.aclose()
                raise IOError(f"S3 get failed: HTTP {resp.status_code}")

            async def stream_iterator():
                try:
                    async for chunk in resp.aiter_bytes(64 * 1024):
                        yield chunk
                finally:
                    await resp.aclose()
                    await client.aclose()

            return stream_iterator()
        except Exception:
            await client.aclose()
            raise

    async def exists(self, storage_key: str) -> bool:
        clean_key = storage_key.strip("/\\").replace("\\", "/")
        url = self._get_object_url(clean_key)
        headers = self._sign_headers("HEAD", f"/{self.bucket_name}/{clean_key}", "UNSIGNED-PAYLOAD", {})

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.head(url, headers=headers)
            return resp.status_code == 200

    async def delete_file(self, storage_key: str) -> bool:
        clean_key = storage_key.strip("/\\").replace("\\", "/")
        url = self._get_object_url(clean_key)
        headers = self._sign_headers("DELETE", f"/{self.bucket_name}/{clean_key}", "UNSIGNED-PAYLOAD", {})

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.delete(url, headers=headers)
            return resp.status_code in (200, 204)

    def get_access_url(self, storage_key: str, expires_in: int = 3600) -> str:
        clean_key = storage_key.strip("/\\").replace("\\", "/")
        # Always proxy through authenticated backend storage proxy to maintain tenant and access control
        return f"{self.base_url_prefix}/{clean_key}"
