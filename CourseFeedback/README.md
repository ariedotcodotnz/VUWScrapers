How to Use the Scraper
Installation

Save the Python script as vuw_feedback_scraper.py
Install dependencies:
bashpip install -r requirements.txt


Basic Usage
bash# Scrape all courses from your CSV file
python vuw_feedback_scraper.py courses_2025.csv feedback_results.csv

# Also check for distance mode offerings
python vuw_feedback_scraper.py courses_2025.csv feedback_results.csv --distance

# Use a longer delay between requests (be respectful to the server)
python vuw_feedback_scraper.py courses_2025.csv feedback_results.csv --delay 2.0

# Resume from a specific course if interrupted
python vuw_feedback_scraper.py courses_2025.csv feedback_results.csv --resume COMP102
Features

Automatic Course Code Parsing: The scraper automatically splits course codes like "COMP102" into letter and number parts.
Comprehensive Data Extraction:

Faculty code
Course year
Number of responses and enrolled students
All 9 question median scores (both faculty and course)
Question text
Any warnings (e.g., low response rate)


Progress Saving: Results are saved every 10 courses, so you won't lose data if the script is interrupted.
Resume Capability: If the script stops, you can resume from where it left off using the --resume flag.
Distance Mode Support: Optionally check for distance mode offerings of courses.
Respectful Scraping: Includes delays between requests to avoid overloading the server.

Output Format
The scraper creates a CSV file with columns including:

course_code: Full course code (e.g., "COMP102")
course_title, course_points: From your input CSV
distance_mode: Whether this is a distance offering
faculty: Faculty code (e.g., "FENG")
course_year: Year of the feedback data
num_responses, num_enrolled: Student participation
faculty_median_q1 through faculty_median_q9: Faculty median scores
course_median_q1 through course_median_q9: Course-specific median scores
question_1_text through question_9_text: The actual question text
warnings: Any warnings about data quality

Notes

The scraper handles courses that don't have feedback data gracefully
It logs progress and any errors encountered
Be patient - with ~3335 courses and a 1-second delay, the full scrape will take about an hour
The server may not have feedback for all courses (some may not have been evaluated recently)