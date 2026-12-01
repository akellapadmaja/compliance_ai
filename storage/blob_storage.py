import os
import tempfile

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

ACCOUNT_URL = "https://complianceaiblob2026.blob.core.windows.net"
CONTAINER_NAME = "compliance-documents"

credential = DefaultAzureCredential()

blob_service_client = BlobServiceClient(
    account_url=ACCOUNT_URL,
    credential=credential
)


def upload_file(file, blob_name: str):
    blob_client = blob_service_client.get_blob_client(
        container=CONTAINER_NAME,
        blob=blob_name
    )

    blob_client.upload_blob(file, overwrite=True)

    return blob_client.url

def download_file(blob_name: str):

    blob_client = blob_service_client.get_blob_client(
        container=CONTAINER_NAME,
        blob=blob_name
    )

    file_extension = os.path.splitext(blob_name)[1]

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=file_extension
    )

    with open(temp_file.name, "wb") as file:
        download_stream = blob_client.download_blob()
        download_stream.readinto(file)

    return temp_file.name