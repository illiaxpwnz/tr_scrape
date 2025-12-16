# Google SERP Scraper for Turkey (TR)

A Python script to scrape Google Search Engine Results Pages (SERP) for Turkey using the DataForSEO API. This tool reads keywords organized in clusters and outputs intersection analysis showing which domains appear most frequently across related searches.

## Features

- **Cluster-based keyword organization** - Group related keywords together
- **Domain intersection analysis** - Identify domains that rank across multiple keywords
- **Matrix-style CSV output** - Compare results side-by-side across keywords
- **Top 5 intersectors tracking** - See which domains dominate each cluster
- Scrapes Google search results specifically for Turkey (TR)
- Outputs top 10 organic results per keyword
- URL-focused output (no titles or descriptions)
- Rate limiting to respect API usage
- Comprehensive error handling

## Prerequisites

- Python 3.7+
- DataForSEO API account ([Sign up here](https://dataforseo.com/))

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd tr_scrape
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your API credentials:
```bash
cp .env.example .env
```

4. Edit `.env` and add your DataForSEO credentials:
```
DATAFORSEO_USERNAME=your_username_here
DATAFORSEO_PASSWORD=your_password_here
```

You can get your credentials from the [DataForSEO API Dashboard](https://app.dataforseo.com/api-dashboard).

## Usage

1. Organize your keywords in `keywords.txt` using cluster format:
```
[Hotels Istanbul]
istanbul oteller
istanbul otel
best hotels istanbul

[Restaurants Istanbul]
istanbul restoran
en iyi restoran istanbul
istanbul yemek

[Tourist Attractions]
istanbul gezilecek yerler
istanbul müzeler
istanbul tarihi yerler
```

**Format Rules:**
- Use `[Cluster Name]` to define a cluster (must be on its own line)
- Add keywords below the cluster header (one per line)
- Blank lines between clusters are optional but recommended for readability
- Keywords without a cluster header will be ignored

2. Run the scraper:
```bash
python scraper.py
```

3. Check the results in `results.csv`

## Output Format

The CSV file uses a **matrix format** with cluster-based intersection analysis:

### Structure:
- **Cluster Header**: `Cluster: [Name]`
- **Column Headers**: `Position | Keyword1 | Keyword2 | ... | Top 5 Intersectors`
- **Data Rows**: 10 rows (positions 1-10) containing URLs only
- **Top 5 Intersectors**: Domain names with appearance counts (shown in first row)

### Example Output:

```csv
Cluster: Hotels Istanbul
Position,istanbul oteller,istanbul otel,best hotels istanbul,Top 5 Intersectors
1,https://example1.com,https://example2.com,https://example1.com,"example1.com (5), example2.com (4), example3.com (3)"
2,https://example3.com,https://example1.com,https://example4.com,
3,https://example2.com,https://example5.com,https://example2.com,
...
10,https://example8.com,https://example9.com,https://example10.com,

Cluster: Restaurants Istanbul
Position,istanbul restoran,en iyi restoran istanbul,Top 5 Intersectors
1,https://restaurant1.com,https://restaurant2.com,"restaurant1.com (3), restaurant2.com (2)"
...
```

### Key Points:
- **URLs only** - No titles, descriptions, or parsed domains in the main matrix
- **Top 10 positions** - Only the top 10 organic results per keyword
- **Empty cells** - If a keyword has fewer than 10 results, cells are left empty
- **Intersection counts** - Shows how many times each domain appears across all keywords in the cluster
- **Single CSV** - All clusters are saved in one file, separated by blank rows

## Configuration

You can modify these settings in `scraper.py`:

- `LOCATION_CODE`: Default is 2792 (Turkey)
- `LANGUAGE_CODE`: Default is 'tr' (Turkish)
- `DEVICE`: Default is 'desktop' (can be 'mobile')
- `DEPTH`: Default is 10 (top 10 results)

## API Information

This script uses the DataForSEO Google Organic SERP Live Advanced endpoint:
- Endpoint: `https://api.dataforseo.com/v3/serp/google/organic/live/advanced`
- Documentation: [DataForSEO SERP API Docs](https://docs.dataforseo.com/v3/serp/google/organic/live/advanced/)

## Rate Limits

- The script includes a 1-second delay between requests
- DataForSEO allows up to 2000 API calls per minute
- Each request costs API credits based on your plan

## Error Handling

The script handles:
- Missing credentials
- Network errors
- API errors
- Missing keywords file
- Invalid JSON responses

## Troubleshooting

**No results found:**
- Check your API credentials in `.env`
- Verify you have sufficient API credits
- Ensure `keywords.txt` exists and contains keywords

**Authentication errors:**
- Double-check your username and password
- Ensure there are no extra spaces in `.env`

**Rate limiting:**
- Increase the sleep time between requests if needed
- Check your API rate limits on the DataForSEO dashboard

## License

MIT

## Support

For DataForSEO API issues, contact [DataForSEO Support](https://dataforseo.com/contact)
