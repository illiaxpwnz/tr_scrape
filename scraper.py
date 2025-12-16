#!/usr/bin/env python3
"""
Google SERP Scraper for Turkey (TR) using DataForSEO API
Reads keywords from keywords.txt with cluster support and outputs intersection analysis to CSV
"""

import os
import csv
import json
import time
import base64
import re
from typing import List, Dict, Tuple
from collections import Counter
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


def parse_keywords_with_clusters(filename: str = 'keywords.txt') -> Dict[str, List[str]]:
    """
    Parse keywords file with cluster support.
    Format: [Cluster Name] followed by keywords
    Returns: Dict with cluster names as keys and list of keywords as values
    """
    clusters = {}
    current_cluster = None
    cluster_pattern = re.compile(r'^\[(.+)\]$')

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                # Check if line is a cluster header
                match = cluster_pattern.match(line)
                if match:
                    current_cluster = match.group(1)
                    clusters[current_cluster] = []
                elif current_cluster:
                    clusters[current_cluster].append(line)

        total_keywords = sum(len(kws) for kws in clusters.values())
        print(f"✓ Loaded {len(clusters)} clusters with {total_keywords} total keywords from {filename}")
        for cluster, keywords in clusters.items():
            print(f"  - {cluster}: {len(keywords)} keywords")

        return clusters

    except FileNotFoundError:
        print(f"✗ Error: {filename} not found")
        return {}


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


def calculate_intersections(cluster_results: Dict[str, List[Dict]]) -> Counter:
    """
    Calculate domain intersections across all keywords in a cluster
    Returns: Counter of domain frequencies
    """
    domain_counter = Counter()

    for results in cluster_results.values():
        for result in results:
            domain = result.get('domain', '')
            if domain:
                domain_counter[domain] += 1

    return domain_counter


def save_clustered_csv(clustered_data: Dict[str, Dict[str, List[Dict]]], output_file: str = 'results.csv'):
    """
    Save clustered results to CSV in matrix format with intersection analysis
    Format:
    - Cluster header
    - Column headers: Position, KW1, KW2, ..., Top 5 Intersectors
    - 10 rows (positions 1-10) with URLs only
    - Top 5 intersectors column shows domains with counts
    """
    if not clustered_data:
        print("\n✗ No results to save")
        return

    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            for cluster_name, cluster_results in clustered_data.items():
                # Calculate domain intersections for this cluster
                domain_counts = calculate_intersections(cluster_results)
                top_intersectors = domain_counts.most_common(5)

                # Write cluster header
                writer.writerow([f"Cluster: {cluster_name}"])

                # Prepare column headers
                keywords = list(cluster_results.keys())
                headers = ['Position'] + keywords + ['Top 5 Intersectors']
                writer.writerow(headers)

                # Build matrix for positions 1-10
                for position in range(1, 11):
                    row = [position]

                    # Add URL for each keyword at this position
                    for keyword in keywords:
                        results = cluster_results[keyword]
                        # Find result at this position (position is 1-indexed)
                        url = ''
                        for result in results:
                            if result.get('position') == position:
                                url = result.get('url', '')
                                break
                        row.append(url)

                    # Add top 5 intersectors (only on first row to avoid repetition)
                    if position == 1:
                        intersectors_str = ', '.join([f"{domain} ({count})" for domain, count in top_intersectors])
                        row.append(intersectors_str)
                    else:
                        row.append('')

                    writer.writerow(row)

                # Add blank row between clusters
                writer.writerow([])

        print(f"\n✓ Results saved to {output_file}")
        print(f"  Total clusters: {len(clustered_data)}")

    except Exception as e:
        print(f"\n✗ Error saving CSV: {e}")


def main():
    """Main execution function"""
    print("=" * 60)
    print("Google SERP Scraper for Turkey (TR) - DataForSEO API")
    print("Cluster-based Keyword Intersection Analysis")
    print("=" * 60)
    print()

    # Parse keywords with clusters
    clusters = parse_keywords_with_clusters('keywords.txt')

    if not clusters:
        print("\n✗ No clusters found. Format keywords.txt with [Cluster Name] headers")
        return

    # Data structure: {cluster_name: {keyword: [results]}}
    clustered_data = {}

    # Process each cluster
    for cluster_name, keywords in clusters.items():
        print(f"\n{'=' * 60}")
        print(f"Processing Cluster: {cluster_name}")
        print(f"{'=' * 60}")

        cluster_results = {}

        for i, keyword in enumerate(keywords, 1):
            print(f"[{i}/{len(keywords)}]", end=" ")
            results = scrape_keyword(keyword)
            cluster_results[keyword] = results

            # Rate limiting - be respectful to the API
            if i < len(keywords):
                time.sleep(1)  # Wait 1 second between requests

        clustered_data[cluster_name] = cluster_results

    # Save to CSV with intersection analysis
    save_clustered_csv(clustered_data)

    print("\n" + "=" * 60)
    print("Scraping complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
