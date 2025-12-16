# Google SERP Scraper for Turkey (TR)

A Python script to scrape Google Search Engine Results Pages (SERP) for Turkey using the DataForSEO API. This tool reads keywords from a text file and outputs the top 10 organic search results to a CSV file.

## Features

- Scrapes Google search results specifically for Turkey (TR)
- Reads keywords from `keywords.txt` (one keyword per line)
- Outputs top 10 organic results to CSV
- Includes position, title, URL, description, and domain for each result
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

1. Add your keywords to `keywords.txt` (one keyword per line):
```
istanbul oteller
en iyi restoranlar ankara
türkiye tatil yerleri
```

2. Run the scraper:
```bash
python scraper.py
```

3. Check the results in `results.csv`

## Output Format

The CSV file contains the following columns:

| Column | Description |
|--------|-------------|
| keyword | The search keyword |
| position | Ranking position in search results |
| title | Page title |
| url | Full URL of the result |
| description | Meta description/snippet |
| domain | Domain name |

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

## Example Output

```csv
keyword,position,title,url,description,domain
istanbul oteller,1,Best Hotels in Istanbul,https://example.com,Find the best hotels...,example.com
istanbul oteller,2,Istanbul Hotel Guide,https://example2.com,Complete guide to...,example2.com
```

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
