#!/usr/bin/env python3
"""
Test script for the Phishing Detection API
"""

import requests
import json
import sys

def test_api(api_endpoint, test_urls):
    """Test the API with various URLs"""
    
    print(f"Testing API endpoint: {api_endpoint}")
    print("=" * 50)
    
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n{i}. Testing URL: {url}")
        
        payload = {'url': url}
        
        try:
            response = requests.post(
                api_endpoint,
                headers=headers,
                data=json.dumps(payload),
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                prediction = result.get('prediction', 'Unknown')
                confidence = result.get('confidence', 0)
                
                print(f"   ✅ Status: {response.status_code}")
                print(f"   📊 Prediction: {prediction}")
                print(f"   🎯 Confidence: {confidence:.2%}")
                
                if prediction == 'Phishing':
                    print("   ⚠️  WARNING: This URL is flagged as phishing!")
                else:
                    print("   ✅ This URL appears to be safe")
                    
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                print(f"   📝 Response: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Request failed: {str(e)}")
        except json.JSONDecodeError as e:
            print(f"   ❌ Invalid JSON response: {str(e)}")

def main():
    # Update this with your actual API endpoint
    api_endpoint = "https://your-api-id.execute-api.us-east-1.amazonaws.com/prod/predict"
    
    if len(sys.argv) > 1:
        api_endpoint = sys.argv[1]
    
    # Test URLs - mix of legitimate and suspicious
    test_urls = [
        # Legitimate URLs
        "https://www.google.com",
        "https://www.amazon.com",
        "https://www.github.com",
        "https://www.stackoverflow.com",
        
        # Suspicious URLs (simulated)
        "http://secure-paypal-update.suspicious-domain.tk",
        "https://amazon-security-alert.fake-site.ml",
        "http://microsoft-account-verify.phishing.ga",
        "https://bank-account-suspended.fake-bank.tk"
    ]
    
    print("🧪 Phishing Detection API Test Suite")
    print("====================================")
    
    test_api(api_endpoint, test_urls)
    
    print("\n" + "=" * 50)
    print("✅ Testing completed!")
    print("\nTo test with your own URL:")
    print(f"python test_api.py {api_endpoint}")

if __name__ == "__main__":
    main()