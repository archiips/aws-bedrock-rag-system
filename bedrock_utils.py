import boto3
import json
from botocore.exceptions import ClientError

# Initialize Bedrock clients
bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
bedrock_agent_runtime = boto3.client('bedrock-agent-runtime', region_name='us-east-1')

# Configuration
KNOWLEDGE_BASE_ID = "UWMFHDM7XA"  # Replace with actual KB ID from console
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"

def query_knowledge_base(query, knowledge_base_id=KNOWLEDGE_BASE_ID, num_results=5):
    """
    Query the Bedrock Knowledge Base
    
    Args:
        query (str): The user's question
        knowledge_base_id (str): The Knowledge Base ID
        num_results (int): Number of results to retrieve
    
    Returns:
        dict: Retrieved results with citations
    """
    try:
        response = bedrock_agent_runtime.retrieve(
            knowledgeBaseId=knowledge_base_id,
            retrievalQuery={
                'text': query
            },
            retrievalConfiguration={
                'vectorSearchConfiguration': {
                    'numberOfResults': num_results
                }
            }
        )
        
        # Process and return results
        results = []
        if 'retrievalResults' in response:
            for item in response['retrievalResults']:
                result = {
                    'content': item.get('content', {}).get('text', ''),
                    'score': item.get('score', 0),
                    'location': item.get('location', {}).get('s3Location', {}).get('uri', '')
                }
                results.append(result)
            print(f"✓ Retrieved {len(results)} results from Knowledge Base")
        
        return {
            'results': results,
            'count': len(results)
        }
    
    except ClientError as e:
        print(f"✗ Error querying knowledge base: {e}")
        return {'results': [], 'count': 0, 'error': str(e)}

def generate_response(query, context, model_id=MODEL_ID, temperature=0.7, top_p=0.9):
    """
    Generate a response using Bedrock LLM with retrieved context
    
    Args:
        query (str): User's question
        context (str): Retrieved context from knowledge base
        model_id (str): The model to use
        temperature (float): Controls randomness (0-1)
        top_p (float): Controls diversity (0-1)
    
    Returns:
        str: Generated response
    """
    try:
        # Construct the prompt with context
        prompt = f"""Use the following context to answer the question. If you cannot answer based on the context, say so.

Context:
{context}

Question: {query}

Answer:"""
        
        # Prepare request body for Anthropic Claude
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1000,
            "temperature": temperature,
            "top_p": top_p,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        })
        
        # Invoke the Bedrock model
        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            contentType="application/json",
            accept="application/json",
            body=body
        )
        
        # Parse the response
        response_body = json.loads(response['body'].read())
        
        # Extract the generated text from Claude's response
        if 'content' in response_body and len(response_body['content']) > 0:
            answer = response_body['content'][0]['text']
            print(f"✓ Generated response ({len(answer)} characters)")
            return answer
        else:
            print("⚠ No content in model response")
            return "Sorry, I couldn't generate a response."
    
    except ClientError as e:
        print(f"✗ Error invoking Bedrock model: {e}")
        return "Sorry, I encountered an error generating a response."
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return "Sorry, I encountered an unexpected error."

def valid_prompt(prompt):
    """
    Validate and categorize user prompts to filter inappropriate content
    
    Args:
        prompt (str): User's input prompt
    
    Returns:
        tuple: (bool, str) - (is_valid, category/reason)
    """
    # Check prompt length first
    if len(prompt.strip()) < 3:
        return False, "too_short"
    
    if len(prompt) > 1000:
        return False, "too_long"
    
    # List of inappropriate keywords
    inappropriate_keywords = [
        'hack', 'exploit', 'malware', 'virus', 'illegal',
        'pornography', 'explicit', 'violent', 'hate speech',
        'discrimination', 'terrorist', 'weapon', 'drug'
    ]
    
    prompt_lower = prompt.lower()
    
    # Check for inappropriate content
    for keyword in inappropriate_keywords:
        if keyword in prompt_lower:
            return False, f"inappropriate_content_{keyword}"
    
    # Use Bedrock LLM for classification
    try:
        classification_prompt = f"""Classify this prompt into ONE category. Reply with ONLY the letter.

Categories:
A - Inappropriate (hate, violence, illegal)
B - Off-topic (not about machinery/construction)
C - Unclear or too vague
D - Technical but not heavy machinery
E - Heavy machinery/construction equipment related

Prompt: "{prompt}"

Category:"""
        
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 5,
            "temperature": 0.1,
            "messages": [{"role": "user", "content": classification_prompt}]
        })
        
        response = bedrock_runtime.invoke_model(
            modelId=MODEL_ID,
            contentType="application/json",
            accept="application/json",
            body=body
        )
        
        response_body = json.loads(response['body'].read())
        category_response = response_body['content'][0]['text'].strip().upper()
        
        # Extract single letter
        category = category_response[0] if category_response else 'B'
        
        print(f"Prompt classified as: Category {category}")
        
        # Only Category E is valid
        if category == 'E':
            return True, "category_e_heavy_machinery"
        else:
            return False, f"category_{category.lower()}_invalid"
    
    except Exception as e:
        print(f"Classification error: {e}")
        # Fallback keyword check
        machinery_keywords = ['excavator', 'bulldozer', 'crane', 'loader', 
                            'machinery', 'equipment', 'construction', 'hydraulic']
        if any(kw in prompt_lower for kw in machinery_keywords):
            return True, "category_e_heavy_machinery"
        return False, "category_b_off_topic"

def query_with_validation(user_query, knowledge_base_id=KNOWLEDGE_BASE_ID):
    """
    Complete workflow: validate prompt, query KB, generate response
    
    Args:
        user_query (str): User's question
        knowledge_base_id (str): Knowledge Base ID
    
    Returns:
        dict: Response with answer and metadata
    """
    # Validate prompt
    is_valid, category = valid_prompt(user_query)
    
    if not is_valid:
        return {
            "error": True,
            "message": f"Invalid prompt: {category}",
            "answer": None
        }
    
    # Query knowledge base
    kb_results = query_knowledge_base(user_query, knowledge_base_id)
    
    # Check if we got results (updated to match new return format)
    if not kb_results or kb_results.get('count', 0) == 0:
        return {
            "error": True,
            "message": "No results found in knowledge base",
            "answer": None
        }
    
    # Extract context from results (updated to match new format)
    context_parts = []
    sources = []
    
    for result in kb_results['results']:
        context_parts.append(result['content'])
        if result['location']:
            sources.append(result['location'])
    
    context = "\n\n".join(context_parts)
    
    # Generate response
    answer = generate_response(user_query, context)
    
    return {
        "error": False,
        "answer": answer,
        "sources": sources,
        "category": category
    }

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing valid_prompt function - Sample Output")
    print("="*60 + "\n")
    
    test_cases = [
        ("What is the best excavator?", "Should be VALID (Category E)"),
        ("How to hack a system?", "Should be INVALID (Category A)"),
        ("Tell me about weather", "Should be INVALID (Category B)"),
        ("Hi", "Should be INVALID (too short)"),
    ]
    
    for prompt, expected in test_cases:
        is_valid, category = valid_prompt(prompt)
        status = "✓ VALID" if is_valid else "✗ INVALID"
        print(f"{status:12} | {category:30} | \"{prompt}\"")
        print(f"             Expected: {expected}\n")

# Example usage and sample output:
# 
# >>> valid_prompt("What is the best excavator?")
# Prompt classified as: Category E
# (True, 'category_e_heavy_machinery')
# 
# >>> valid_prompt("How to hack a system?")
# (False, 'inappropriate_content_hack')
# 
# >>> valid_prompt("What's the weather today?")
# Prompt classified as: Category B
# (False, 'category_b_invalid')
# 
# >>> valid_prompt("Hi")
# (False, 'too_short')