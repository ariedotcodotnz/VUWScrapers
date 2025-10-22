# VUW Scrapers

A collection of web scrapers for Victoria University of Wellington (VUW) data. These tools help extract and analyze course information, course feedback, and other academic data from VUW's web services.

## Overview

This repository contains three main scrapers:

1. **Course Listings** - Scrapes course catalog information including course codes, titles, descriptions, prerequisites, and timetable data
2. **Course Feedback** - Scrapes student feedback data for courses including median scores and survey responses
3. **Course Feedback Staff View** - Alternative scraper for course feedback (staff view)

## Features

- **Concurrent scraping** - Fast async scraping using `asyncio` and `aiohttp`
- **Comprehensive data extraction** - Captures course details, prerequisites, restrictions, timetables, and feedback scores
- **CSV export** - All data is saved to CSV files for easy analysis
- **Progress tracking** - Automatic saving of partial results
- **Configurable** - Adjustable concurrency levels and request timeouts
- **Robust error handling** - Gracefully handles missing data and network errors

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/ariedotcodotnz/VUWScrapers.git
cd VUWScrapers
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Course Listings Scraper

Scrapes course information from the VUW course catalog.

```bash
cd CourseListings

# Scrape courses for the last 3 years
python main.py 3

# Scrape courses from 2020-2025
python main.py 5 --start-year 2025

# Scrape only the current year
python main.py 0
```

**Output:** Creates `courses_YYYY.csv` files with course details including:
- Course code, title, description
- Points, prerequisites, restrictions
- Timetable information
- Course notes

### Course Feedback Scraper

Fast async scraper for student feedback data.

```bash
cd CourseFeedback

# Basic usage - scrape feedback for courses from a CSV file
python main.py courses_2025.csv feedback_results.csv

# Use more concurrent requests for faster scraping
python main.py courses_2025.csv feedback_results.csv --concurrent 20

# Also check for distance mode offerings
python main.py courses_2025.csv feedback_results.csv --distance

# Custom timeout and batch size
python main.py courses_2025.csv feedback_results.csv --concurrent 15 --timeout 60 --batch-size 200
```

**Input:** CSV file with course information (output from Course Listings scraper)

**Output:** CSV file with feedback data including:
- Faculty and course median scores (9 questions)
- Number of responses and enrolled students
- Question text
- Warnings about data quality

### Course Feedback Staff View

Alternative feedback scraper:

```bash
cd CourseFeedbackStaffView
python main.py
```

## Project Structure

```
VUWScrapers/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── LICENSE                           # License information
├── .gitignore                        # Git ignore file
├── CourseFeedback/                   # Course feedback scraper
│   ├── README.md                     # Detailed usage instructions
│   ├── main.py                       # Fast async feedback scraper
│   └── debug.py                      # Debug parser for testing
├── CourseFeedbackStaffView/          # Staff view feedback scraper
│   └── main.py                       # Staff view scraper
└── CourseListings/                   # Course catalog scraper
    ├── README.md                     # Detailed usage instructions
    └── main.py                       # Course listings scraper
```

## How It Works

### Course Listings Scraper

1. Fetches course data from VUW's course catalog service
2. Parses HTML to extract course information
3. Handles prerequisites, restrictions, and timetable data
4. Saves data to year-specific CSV files

### Course Feedback Scraper

1. Reads course codes from input CSV
2. Makes concurrent POST requests to VUW's feedback display service
3. Parses feedback tables to extract:
   - Faculty and course median scores
   - Response rates
   - Survey questions
4. Saves results in batches to prevent data loss
5. Supports resume capability for interrupted scrapes

## Performance

- **Sequential scraping:** ~1 course per second with 1-second delay
- **Concurrent scraping:** 5-20 courses per second with 10-20 concurrent requests
- **Full catalog:** ~3,335 courses in 3-10 minutes (vs. 1+ hour sequential)

## Best Practices

1. **Be respectful to servers:**
   - Use reasonable concurrency levels (5-20 concurrent requests)
   - Don't overwhelm the VUW servers
   - Consider using delays during peak hours

2. **Data management:**
   - Results are saved in batches - check output files regularly
   - Resume interrupted scrapes using the `--resume` flag (where available)
   - Keep backups of important data

3. **Error handling:**
   - Check logs for warnings and errors
   - Some courses may not have feedback data - this is normal
   - Network errors are logged but don't stop the scraper

## Troubleshooting

### "No feedback table found"
- Course may not have feedback data for the requested year
- Check if the course code is correct
- Try different years or distance mode

### Timeout errors
- Increase the timeout: `--timeout 60`
- Reduce concurrency: `--concurrent 5`
- Check your network connection

### Missing dependencies
```bash
pip install -r requirements.txt
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is provided for educational and research purposes. Please review the LICENSE file for details.

## Disclaimer

These scrapers are designed for academic research and personal use. Please:
- Respect VUW's terms of service
- Don't overload their servers
- Use the data responsibly
- Don't redistribute without permission

The data scraped belongs to Victoria University of Wellington. This project is not officially affiliated with or endorsed by VUW.

## Author

Created by the VUW community for educational purposes.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation in subdirectory README files
- Review the code comments for technical details
