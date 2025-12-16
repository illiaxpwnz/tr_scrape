#!/usr/bin/env python3
"""
Google SERP Scraper for Turkey (TR) using DataForSEO API
Reads keywords from keywords.txt and outputs top 10 results to CSV
"""

import os
import csv
import json
import time
import base64
from typing import List, Dict
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# DataForSEO API Configuration
API_USERNAME = os.getenv('DATAFORSEO_USERNAME')
API_PASSWORD = os.getenv('DATAFORSEO_PASSWORD')
API_ENDPOINT = 'https://api.dataforseo.com/v3/serp/google/organic/live/advanced'

# Turkey configuration
LOCATION_CODE = 2792  # Turkey country code
LANGUAGE_CODE = 'tr'  # Turkish language
DEVICE = 'desktop'
DEPTH = 10  # Get top 10 results


def get_auth_header() -> Dict[str, str]:
    """Generate authentication header for DataForSEO API"""
    if not API_USERNAME or not API_PASSWORD:
        raise ValueError("API credentials not found. Please set DATAFORSEO_USERNAME and DATAFORSEO_PASSWORD in .env file")

    credentials = f"{API_USERNAME}:{API_PASSWORD}"
    encoded_credentials = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')

    return {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/json'
    }


def read_keywords(filename: str = 'keywords.txt') -> List[str]:
    """Read keywords from text file, one per line"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            keywords = [line.strip() for line in f if line.strip()]
        print(f"✓ Loaded {len(keywords)} keywords from {filename}")
        return keywords
    except FileNotFoundError:
        print(f"✗ Error: {filename} not found")
        return []


def scrape_keyword(keyword: str) -> List[Dict]:
    """
    Scrape Google SERP for a single keyword in Turkey
    Returns list of top 10 organic results
    """
    headers = get_auth_header()

    payload = [{
        "keyword": keyword,
        "location_code": LOCATION_CODE,
        "language_code": LANGUAGE_CODE,
        "device": DEVICE,
        "depth": DEPTH
    }]

    try:
        print(f"  Searching for: {keyword}")
        response = requests.post(API_ENDPOINT, headers=headers, json=payload, timeout=30)
        response.raise_for_status()

        data = response.json()

        # Check for API errors
        if data.get('status_code') != 20000:
            print(f"  ✗ API Error: {data.get('status_message', 'Unknown error')}")
            return []

        # Extract organic results
        results = []
        tasks = data.get('tasks', [])

        if tasks and tasks[0].get('result'):
            result_data = tasks[0]['result'][0]
            items = result_data.get('items', [])

            # Filter only organic results
            organic_items = [item for item in items if item.get('type') == 'organic']

            # Get top 10
            for item in organic_items[:10]:
                results.append({
                    'keyword': keyword,
                    'position': item.get('rank_absolute', item.get('rank_group', 'N/A')),
                    'title': item.get('title', ''),
                    'url': item.get('url', ''),
                    'description': item.get('description', ''),
                    'domain': item.get('domain', '')
                })

            print(f"  ✓ Found {len(results)} organic results")
        else:
            print(f"  ✗ No results found")

        return results

    except requests.exceptions.RequestException as e:
        print(f"  ✗ Request error: {e}")
        return []
    except json.JSONDecodeError as e:
        print(f"  ✗ JSON decode error: {e}")
        return []
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}")
        return []


def save_to_csv(all_results: List[Dict], output_file: str = 'results.csv'):
    """Save results to CSV file"""
    if not all_results:
        print("\n✗ No results to save")
        return

    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['keyword', 'position', 'title', 'url', 'description', 'domain']
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(all_results)

        print(f"\n✓ Results saved to {output_file}")
        print(f"  Total rows: {len(all_results)}")

    except Exception as e:
        print(f"\n✗ Error saving CSV: {e}")


def main():
    """Main execution function"""
    print("=" * 60)
    print("Google SERP Scraper for Turkey (TR) - DataForSEO API")
    print("=" * 60)
    print()

    # Read keywords
    keywords = read_keywords('keywords.txt')

    if not keywords:
        print("\n✗ No keywords to process. Add keywords to keywords.txt (one per line)")
        return

    # Scrape each keyword
    all_results = []

    print(f"\nProcessing {len(keywords)} keywords...\n")

    for i, keyword in enumerate(keywords, 1):
        print(f"[{i}/{len(keywords)}]", end=" ")
        results = scrape_keyword(keyword)
        all_results.extend(results)

        # Rate limiting - be respectful to the API
        if i < len(keywords):
            time.sleep(1)  # Wait 1 second between requests

    # Save to CSV
    save_to_csv(all_results)

    print("\n" + "=" * 60)
    print("Scraping complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
