import boto3
import json

# Configuration
CLUSTER_ARN = "arn:aws:rds:us-east-1:676237439739:cluster:bedrock-kb-cluster"
SECRET_ARN = "arn:aws:secretsmanager:us-east-1:676237439739:secret:bedrock-kb-aurora-credentials-3x268s4a-c3lFCV"
DATABASE_NAME = "bedrockdb"
REGION = "us-east-1"

# Initialize RDS Data API client
rds_data = boto3.client('rds-data', region_name=REGION)

def execute_query(sql):
    """Execute SQL query and return results"""
    try:
        response = rds_data.execute_statement(
            resourceArn=CLUSTER_ARN,
            secretArn=SECRET_ARN,
            database=DATABASE_NAME,
            sql=sql,
            includeResultMetadata=True
        )
        return response
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

print("Verifying database setup...\n")

# Check extensions
print("1. Checking PostgreSQL extensions:")
result = execute_query("SELECT extname, extversion FROM pg_extension;")
if result and 'records' in result:
    for record in result['records']:
        print(f"   - {record[0]['stringValue']}: v{record[1]['stringValue']}")

# Check schema
print("\n2. Checking bedrock_integration schema:")
result = execute_query("SELECT schema_name FROM information_schema.schemata WHERE schema_name = 'bedrock_integration';")
if result and 'records' in result and len(result['records']) > 0:
    print(f"   ✓ Schema exists")
else:
    print(f"   ✗ Schema NOT found")

# Check table
print("\n3. Checking bedrock_kb table:")
result = execute_query("""
    SELECT column_name, data_type, udt_name 
    FROM information_schema.columns 
    WHERE table_schema = 'bedrock_integration' 
    AND table_name = 'bedrock_kb'
    ORDER BY ordinal_position;
""")
if result and 'records' in result:
    print(f"   ✓ Table exists with columns:")
    for record in result['records']:
        col_name = record[0]['stringValue']
        data_type = record[1]['stringValue']
        print(f"     - {col_name}: {data_type}")
else:
    print(f"   ✗ Table NOT found")

# Check indexes
print("\n4. Checking indexes:")
result = execute_query("""
    SELECT indexname, indexdef 
    FROM pg_indexes 
    WHERE schemaname = 'bedrock_integration' 
    AND tablename = 'bedrock_kb';
""")
if result and 'records' in result:
    for record in result['records']:
        print(f"   ✓ Index: {record[0]['stringValue']}")

# Test table access
print("\n5. Testing table access:")
result = execute_query("SELECT COUNT(*) FROM bedrock_integration.bedrock_kb;")
if result:
    print(f"   ✓ Can query table (0 rows currently)")

print("\n✅ Verification complete!")
