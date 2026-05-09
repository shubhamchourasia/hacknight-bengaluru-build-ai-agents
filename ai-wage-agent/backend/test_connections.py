import os
import boto3
import requests
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

# Load the environment variables from the .env file
load_dotenv()

def test_aws_bedrock():
    print("\n--- Testing AWS Bedrock ---")
    try:
        # Create a Bedrock client using the credentials from the environment
        client = boto3.client(
            service_name='bedrock',
            region_name=os.getenv("AWS_REGION"),
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
        )
        
        # Test the connection by listing available foundation models
        response = client.list_foundation_models()
        
        # Filter just to see if Claude models are visible
        models = [model['modelId'] for model in response.get('modelSummaries', []) if 'claude' in model['modelId']]
        print("✅ AWS Connection Successful!")
        print(f"Found {len(models)} Claude models available in your region.")
    except Exception as e:
        print("❌ AWS Connection Failed:")
        print(str(e))

def test_elastic():
    print("\n--- Testing Elastic Cloud ---")
    try:
        # Create an Elasticsearch client
        es = Elasticsearch(
            os.getenv("ELASTIC_ENDPOINT"),
            api_key=os.getenv("ELASTIC_API_KEY")
        )
        
        # Ping the cluster to verify connection
        if es.ping():
            info = es.info()
            print("✅ Elastic Connection Successful!")
            print(f"Connected to Cluster: {info['cluster_name']} (Version: {info['version']['number']})")
        else:
            print("❌ Elastic Connection Failed: Could not ping the cluster.")
    except Exception as e:
        print("❌ Elastic Connection Failed:")
        print(str(e))

def test_jina():
    print("\n--- Testing Jina v5 API ---")
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.getenv('JINA_API_KEY')}"
        }
        
        # Using the Jina v5 embedding model
        payload = {
            "model": "jina-embeddings-v5-text-small", 
            "input": ["Minimum wage for construction workers in Karnataka"]
        }
        
        response = requests.post("https://api.jina.ai/v1/embeddings", headers=headers, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            embedding_length = len(data['data'][0]['embedding'])
            print("✅ Jina API Connection Successful!")
            print(f"Generated an embedding vector with {embedding_length} dimensions.")
        else:
            print(f"❌ Jina API Connection Failed: Status Code {response.status_code}")
            print(response.text)
    except Exception as e:
        print("❌ Jina API Connection Failed:")
        print(str(e))

if __name__ == "__main__":
    print("Starting API Integration Tests...")
    test_aws_bedrock()
    test_elastic()
    test_jina()