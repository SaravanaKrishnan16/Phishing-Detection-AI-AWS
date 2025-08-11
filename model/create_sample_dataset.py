import pandas as pd
import numpy as np
from sklearn.datasets import make_classification

def create_sample_phishing_dataset(n_samples=10000, output_file='phishing_dataset.csv'):
    """Create a sample phishing dataset for testing"""
    
    # Generate base features using make_classification
    X, y = make_classification(
        n_samples=n_samples,
        n_features=15,
        n_informative=12,
        n_redundant=3,
        n_classes=2,
        class_sep=0.8,
        random_state=42
    )
    
    # Create feature names
    feature_names = [
        'url_length', 'has_at_symbol', 'subdomain_count', 'excessive_subdomains',
        'has_hex_encoding', 'digit_count', 'is_https', 'special_char_count',
        'domain_length', 'has_ip', 'path_length', 'num_slashes',
        'query_length', 'num_params', 'domain_age'
    ]
    
    # Create DataFrame
    df = pd.DataFrame(X, columns=feature_names)
    
    # Add realistic constraints to features
    df['url_length'] = np.clip(df['url_length'] * 50 + 50, 10, 500).astype(int)
    df['has_at_symbol'] = (df['has_at_symbol'] > 0).astype(int)
    df['subdomain_count'] = np.clip(df['subdomain_count'] + 2, 0, 8).astype(int)
    df['excessive_subdomains'] = (df['subdomain_count'] > 3).astype(int)
    df['has_hex_encoding'] = (df['has_hex_encoding'] > 0).astype(int)
    df['digit_count'] = np.clip(df['digit_count'] * 5 + 5, 0, 50).astype(int)
    df['is_https'] = (df['is_https'] > 0).astype(int)
    df['special_char_count'] = np.clip(df['special_char_count'] * 3 + 3, 0, 30).astype(int)
    df['domain_length'] = np.clip(df['domain_length'] * 10 + 10, 5, 100).astype(int)
    df['has_ip'] = (df['has_ip'] > 0).astype(int)
    df['path_length'] = np.clip(df['path_length'] * 20 + 20, 0, 200).astype(int)
    df['num_slashes'] = np.clip(df['num_slashes'] + 2, 1, 15).astype(int)
    df['query_length'] = np.clip(df['query_length'] * 30, 0, 300).astype(int)
    df['num_params'] = np.clip(df['num_params'] + 1, 0, 20).astype(int)
    df['domain_age'] = np.clip(df['domain_age'] * 1000 + 100, 0, 5000).astype(int)
    
    # Add target variable
    df['class'] = y
    
    # Add some sample URLs for reference
    sample_urls = []
    for i in range(len(df)):
        if y[i] == 1:  # Phishing
            sample_urls.append(f"http://suspicious-site-{i}.tk/login.php")
        else:  # Legitimate
            sample_urls.append(f"https://legitimate-site-{i}.com/page")
    
    df['url'] = sample_urls
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    print(f"Sample dataset created with {n_samples} samples")
    print(f"Phishing samples: {sum(y)}")
    print(f"Legitimate samples: {len(y) - sum(y)}")
    print(f"Dataset saved to: {output_file}")
    
    return df

if __name__ == "__main__":
    create_sample_phishing_dataset()