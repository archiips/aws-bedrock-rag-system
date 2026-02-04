import boto3
import os
from pathlib import Path

# S3 Configuration - UPDATE THIS with your bucket name from Stack 1 outputs
bucket_name = "bedrock-kb-docs-3x268s4a"
prefix = "documents/"

# Initialize S3 client
s3_client = boto3.client('s3', region_name='us-east-1')

def upload_files_to_s3(local_folder, bucket, s3_prefix):
    """Upload all files from local folder to S3 bucket"""
    local_path = Path(local_folder)
    
    if not local_path.exists():
        print(f"Error: Folder {local_folder} does not exist")
        return
    
    files = list(local_path.glob('**/*'))
    
    if not files:
        print(f"No files found in {local_folder}")
        return
    
    for file_path in files:
        if file_path.is_file():
            relative_path = file_path.relative_to(local_path)
            s3_key = f"{s3_prefix}{relative_path}"
            
            try:
                print(f"Uploading {file_path.name} to s3://{bucket}/{s3_key}")
                s3_client.upload_file(
                    str(file_path),
                    bucket,
                    s3_key
                )
                print(f"✓ Successfully uploaded {file_path.name}")
            except Exception as e:
                print(f"✗ Error uploading {file_path.name}: {str(e)}")

if __name__ == "__main__":
    local_folder = "../spec-sheets"
    
    print(f"Starting upload from {local_folder} to S3 bucket: {bucket_name}")
    upload_files_to_s3(local_folder, bucket_name, prefix)
    print("\nUpload complete!")
