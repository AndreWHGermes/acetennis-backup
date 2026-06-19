#!/usr/bin/env python3
"""
Multi-provider LLM testing script for cost optimization analysis.

Usage:
    python3 test_models.py <api_key> <provider>
    
Examples:
    python3 test_models.py sk-or-v1-xxx openrouter
    python3 test_models.py sk-49e openrouter 
    python3 test_models.py sk-gJK tokendance
"""

import urllib.request
import json
import sys
import time

# Provider endpoints
ENDPOINTS = {
    'openrouter': 'https://openrouter.ai/api/v1',
    'deepseek': 'https://api.deepseek.com',
    'tokendance': 'https://token.eastai.com/v1'
}

# Model test sets by provider
TEST_MODELS = {
    'openrouter': [
        # Free tier
        'nvidia/nemotron-4-340b-instruct',
        'microsoft/phi-4',
        
        # Cheap tier  
        'qwen/qwen-3.7-plus',
        'anthropic/claude-haiku',
        
        # Planning tier
        'claude-opus-4.8', 
        'openai/gpt-4o',
        
        # Premium tier
        'claude-3-opus',
        'claude-opus-4.7-fast'
    ],
    'deepseek': [
        'deepseek-v4-pro',
        'deepseek-v4-flash', 
        'deepseek-chat'
    ],
    'tokendance': [
        'gpt-4o',
        'gpt-3.5-turbo',
        'deepseek-chat',
        'claude-4-sonnet'
    ]
}

def test_model(api_key, base_url, model_name, provider='openrouter'):
    """Test a single model with the provider's API."""
    
    # Prepare request data
    data = {
        "model": model_name,
        "messages": [{"role": "user", "content": "Test message for cost analysis"}],
        "max_tokens": 10,
        "temperature": 0.7
    }
    
    # Provider-specific adjustments
    if provider == 'tokendance':
        # Try both formats - responses API and chat API
        endpoints = [
            f"{base_url}/responses",  
            f"{base_url}/chat/completions"
        ]
        if base_url.endswith('/chat/completions'):
            endpoints = [base_url]
        else:
            endpoints = [
                f"{base_url}/responses",
                f"{base_url}/chat/completions"  
            ]
    else:
        endpoints = [f"{base_url}/chat/completions"]
    
    for endpoint in endpoints:
        try:
            # Adjust data for responses API
            if 'responses' in endpoint:
                test_data = {
                    "model": model_name,
                    "input": [{"role": "user", "content": "Test message"}],
                    "max_tokens": 10
                }
            else:
                test_data = data
                
            req_data = json.dumps(test_data).encode()
            
            # Headers
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            # OpenRouter requires referer
            if provider == 'openrouter':
                headers["HTTP-Referer"] = "http://localhost"
            
            req = urllib.request.Request(endpoint, data=req_data, headers=headers)
            
            # Make request
            resp = urllib.request.urlopen(req, timeout=20)
            result = json.loads(resp.read().decode())
            
            # Extract cost info if available
            usage = result.get('usage', {})
            cost = usage.get('total_cost') or usage.get('cost') or 'N/A'
            tokens = usage.get('total_tokens', 'N/A')
            
            api_type = 'responses' if 'responses' in endpoint else 'chat'
            return f"✅ {model_name} → OK ({api_type}, cost: {cost}, tokens: {tokens})"
            
        except urllib.error.HTTPError as e:
            body = e.read().decode()[:200]
            
            # Parse common errors
            if e.code == 401:
                error_type = "🔑 AUTH"
            elif e.code == 403:
                error_type = "🚫 ACCESS" 
            elif e.code == 404:
                error_type = "❓ NOT_FOUND"
            elif e.code == 503:
                error_type = "⚠️  NO_CHANNEL"
            else:
                error_type = f"❌ HTTP_{e.code}"
                
            # Continue trying other endpoints for this model
            if len(endpoints) > 1:
                continue
            else:
                return f"{error_type} {model_name} → {body}"
                
        except Exception as e:
            return f"💥 {model_name} → {str(e)[:100]}"
    
    return f"❌ {model_name} → All endpoints failed"

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 test_models.py <api_key> <provider>")
        print("Providers: openrouter, deepseek, tokendance")
        sys.exit(1)
    
    api_key = sys.argv[1]
    provider = sys.argv[2].lower()
    
    if provider not in ENDPOINTS:
        print(f"Unknown provider: {provider}")
        print(f"Available: {', '.join(ENDPOINTS.keys())}")
        sys.exit(1)
    
    base_url = ENDPOINTS[provider]
    models = TEST_MODELS.get(provider, ['gpt-3.5-turbo'])  # fallback
    
    print(f"Testing {len(models)} models on {provider} ({base_url})")
    print("-" * 60)
    
    working = []
    failed = []
    
    for i, model in enumerate(models, 1):
        print(f"[{i}/{len(models)}] Testing {model}...")
        result = test_model(api_key, base_url, model, provider)
        print(f"  {result}")
        
        if result.startswith('✅'):
            working.append(model)
        else:
            failed.append(model)
            
        # Rate limiting courtesy pause
        if i < len(models):
            time.sleep(1)
    
    print("\n" + "=" * 60)
    print(f"SUMMARY: {len(working)} working, {len(failed)} failed")
    
    if working:
        print(f"\n✅ WORKING ({len(working)}):")
        for model in working:
            print(f"  • {model}")
    
    if failed:
        print(f"\n❌ FAILED ({len(failed)}):")
        for model in failed:
            print(f"  • {model}")

if __name__ == '__main__':
    main()