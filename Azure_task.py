import os
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceExistsError, ServiceRequestError, ClientAuthenticationError

def process_azure_storage(container_name, file_path):
    # Retrieve the connection string from environment variables for security
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    
    # Error Handling: Check if credentials are missing
    if not connection_string:
        print("\n[Error] Missing Credentials! Please set the AZURE_STORAGE_CONNECTION_STRING environment variable.")
        return

    try:
        # Initialize the client
        blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        container_client = blob_service_client.get_container_client(container_name)

        # 1. Create the container (Azure equivalent of S3 bucket)
        print(f"\n[Step 1] Creating container: '{container_name}'...")
        try:
            container_client.create_container()
            print(f"-> Success: Container '{container_name}' created.")
        except ResourceExistsError:
            print(f"-> Notice: Container '{container_name}' already exists. Using existing container.")

        # 2. Upload the file
        blob_name = os.path.basename(file_path)
        blob_client = container_client.get_blob_client(blob_name)

        print(f"\n[Step 2] Uploading '{file_path}' to container as '{blob_name}'...")
        with open(file_path, "rb") as data:
            blob_client.upload_blob(data, overwrite=True)
        print("-> Success: File uploaded safely.")

        # 3. Confirm the upload by listing the objects
        print("\n[Step 3] Confirming upload. Current items in container:")
        blob_list = container_client.list_blobs()
        
        count = 0
        for blob in blob_list:
            print(f"  📁 {blob.name}")
            count += 1
            
        if count == 0:
            print("  (Container is empty)")

    # Error Handling: Check for common failure points
    except ClientAuthenticationError:
        print("\n[Error] Upload Failed: Authentication error. Your connection string or key is invalid.")
    except ServiceRequestError:
        print("\n[Error] Upload Failed: Network error. Cannot reach Microsoft Azure servers.")
    except FileNotFoundError:
        print(f"\n[Error] Upload Failed: The local file '{file_path}' does not exist.")
    except Exception as e:
        print(f"\n[Error] An unexpected error occurred: {e}")

if __name__ == "__main__":
    print("--- Azure Blob Storage Automation Tool ---")
    
    # Reusable inputs instead of hard-coding
    user_container = input("Enter unique container (bucket) name: ").strip().lower()
    user_file_path = input("Enter the full path to your local file: ").strip()
    
    process_azure_storage(user_container, user_file_path)
