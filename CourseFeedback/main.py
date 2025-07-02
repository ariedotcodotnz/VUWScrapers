#!/usr/bin/env python3
"""
Fast VUW Course Feedback Scraper using asyncio
Scrapes student feedback data concurrently for much faster performance
"""

import csv
import asyncio
import aiohttp
from bs4 import BeautifulSoup
import time
import argparse
import re
from datetime import datetime
import sys
from typing import Dict, List, Optional, Tuple
import logging
from asyncio import Semaphore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FastFeedbackScraper:
    """Fast async scraper for VUW course feedback data"""

    def __init__(self, max_concurrent: int = 10, timeout: int = 30):
        self.base_url = "http://www.cad.vuw.ac.nz/feedback/feedback_display.php"
        self.max_concurrent = max_concurrent
        self.timeout = timeout
        self.semaphore = Semaphore(max_concurrent)
        self.session = None
        self.results = []
        self.processed_count = 0
        self.success_count = 0

    async def __aenter__(self):
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        self.session = aiohttp.ClientSession(timeout=timeout)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    def parse_course_code(self, course_code: str) -> Tuple[str, str]:
        """Parse course code into letter and number parts"""
        cleaned_code = course_code.strip().upper().replace(' ', '')
        match = re.match(r'([A-Z]+)(\d+)', cleaned_code)
        if match:
            return match.group(1), match.group(2)
        else:
            raise ValueError(f"Invalid course code format: {course_code}")

    async def scrape_feedback(self, course: Dict, distance: bool = False) -> Optional[Dict]:
        """Scrape feedback for a single course asynchronously"""

        # Get course codes
        if 'letter_code' in course and 'number_code' in course:
            letter_code = course.get('letter_code', '').strip()
            number_code = str(course.get('number_code', '')).strip()
            course_code = f"{letter_code}{number_code}"
        else:
            course_code = course.get('course_code', '').strip()
            if not course_code:
                return None
            try:
                letter_code, number_code = self.parse_course_code(course_code)
            except ValueError:
                logger.warning(f"Skipping invalid course code: {course_code}")
                return None

        # Skip if either part is empty
        if not letter_code or not number_code:
            return None

        # Prepare POST data
        data = {
            'course_code': letter_code,
            'course_number': number_code,
            'courseFormSubmit': 'Submit'
        }

        if distance:
            data['distance'] = 'distance'

        async with self.semaphore:  # Limit concurrent requests
            try:
                async with self.session.post(self.base_url, data=data) as response:
                    if response.status != 200:
                        logger.warning(f"HTTP {response.status} for {course_code}")
                        return None

                    html = await response.text()

                    # Parse HTML
                    soup = BeautifulSoup(html, 'html.parser')

                    # Find the feedback table
                    table = soup.find('table', class_='generaltable')
                    if not table:
                        logger.debug(f"No feedback table found for {course_code}")
                        return None

                    # Extract data
                    feedback_data = {
                        'course_code': course_code,
                        'course_title': course.get('title', ''),
                        'course_points': course.get('points', ''),
                        'distance_mode': distance
                    }

                    rows = table.find_all('tr')

                    # Parse each row
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 2:
                            # Check for course info in the first row with bold text
                            if len(cells) >= 3 and cells[1].find('b'):
                                course_info = cells[1].get_text(strip=True)
                                # Check if this is the course year row (e.g., "COMP102 2023")
                                if re.search(r'\d{4}$', course_info):
                                    feedback_data['course_year'] = course_info.split()[-1]
                                    feedback_data['faculty'] = cells[0].get_text(strip=True)

                            # Number of responses
                            if len(cells) >= 3 and 'Number of responses' in cells[2].get_text():
                                feedback_data['num_responses'] = cells[1].get_text(strip=True)

                            # Number enrolled
                            elif len(cells) >= 3 and 'Number enrolled' in cells[2].get_text():
                                feedback_data['num_enrolled'] = cells[1].get_text(strip=True)

                            # Question responses (Q1-Q9)
                            elif len(cells) >= 3:
                                # Get text content from all cells
                                cell0_text = cells[0].get_text(strip=True)
                                cell1_text = cells[1].get_text(strip=True)

                                # For the third cell, get all text nodes properly
                                cell2_lines = []
                                for string in cells[2].stripped_strings:
                                    cell2_lines.append(string)
                                cell2_text = ' '.join(cell2_lines)

                                # Check for questions - look for Q followed by digit and colon
                                question_match = re.match(r'Q(\d+):\s*(.+)', cell2_text)
                                if question_match:
                                    q_num = question_match.group(1)

                                    # Faculty median
                                    feedback_data[f'faculty_median_q{q_num}'] = cell0_text

                                    # Course median - check for bold
                                    if cells[1].find('b'):
                                        course_median = cells[1].find('b').get_text(strip=True)
                                    else:
                                        course_median = cell1_text
                                    feedback_data[f'course_median_q{q_num}'] = course_median

                                    # Question text - remove the Q#: prefix and scale info
                                    q_text = question_match.group(2)
                                    # Remove scale descriptions like "1 = Strongly Agree, 5 = Strongly Disagree"
                                    q_text = re.sub(r'\s*\d+\s*=\s*[^,]+(,\s*\d+\s*=\s*[^,]+)*', '', q_text)
                                    q_text = q_text.strip()
                                    feedback_data[f'question_{q_num}_text'] = q_text

                    # Check for warnings
                    warnings = []
                    for p in soup.find_all('p'):
                        if p.find('font', color='red'):
                            warnings.append(p.get_text(strip=True))
                    feedback_data['warnings'] = ' | '.join(warnings) if warnings else ''

                    self.success_count += 1
                    return feedback_data

            except asyncio.TimeoutError:
                logger.error(f"Timeout for {course_code}")
                return None
            except Exception as e:
                logger.error(f"Error scraping {course_code}: {e}")
                return None
            finally:
                self.processed_count += 1
                if self.processed_count % 50 == 0:
                    logger.info(f"Progress: {self.processed_count} processed, {self.success_count} with data")

    async def scrape_batch(self, courses: List[Dict], check_distance: bool = False) -> List[Dict]:
        """Scrape a batch of courses concurrently"""
        tasks = []

        for course in courses:
            # Regular offering
            tasks.append(self.scrape_feedback(course, distance=False))

            # Distance offering if requested
            if check_distance:
                tasks.append(self.scrape_feedback(course, distance=True))

        results = await asyncio.gather(*tasks)
        return [r for r in results if r is not None]

    async def scrape_all_courses_async(self, courses: List[Dict], output_file: str,
                                       check_distance: bool = False, batch_size: int = 100):
        """Scrape all courses using async batching"""

        total_courses = len(courses)
        logger.info(f"Starting fast scrape of {total_courses} courses with {self.max_concurrent} concurrent requests")

        start_time = time.time()

        # Process in batches to save memory and allow progress saving
        for i in range(0, total_courses, batch_size):
            batch = courses[i:i + batch_size]
            batch_results = await self.scrape_batch(batch, check_distance)
            self.results.extend(batch_results)

            # Save progress
            if self.results:
                self._save_results(self.results, output_file)

            elapsed = time.time() - start_time
            rate = self.processed_count / elapsed if elapsed > 0 else 0
            logger.info(f"Batch complete: {min(i + batch_size, total_courses)}/{total_courses} courses, "
                        f"{rate:.1f} courses/sec")

        # Final save
        self._save_results(self.results, output_file)

        elapsed = time.time() - start_time
        logger.info(f"Scraping complete in {elapsed:.1f} seconds!")
        logger.info(f"Processed {self.processed_count} courses, found data for {self.success_count}")
        logger.info(f"Average rate: {self.processed_count / elapsed:.1f} courses/second")

        return self.results

    def _save_results(self, results: List[Dict], output_file: str):
        """Save results to CSV file"""
        if not results:
            logger.warning("No results to save")
            return

        # Determine all possible fields
        all_fields = set()
        for result in results:
            all_fields.update(result.keys())

        # Define field order
        field_order = [
            'course_code', 'course_title', 'course_points', 'distance_mode',
            'faculty', 'course_year', 'num_responses', 'num_enrolled', 'warnings'
        ]

        # Add question-related fields
        for i in range(1, 10):
            field_order.extend([
                f'faculty_median_q{i}',
                f'course_median_q{i}',
                f'question_{i}_text'
            ])

        # Add any remaining fields
        for field in sorted(all_fields):
            if field not in field_order:
                field_order.append(field)

        # Write to CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=field_order)
            writer.writeheader()
            writer.writerows(results)


async def main_async():
    """Main async function"""
    parser = argparse.ArgumentParser(
        description='Fast VUW course feedback scraper using concurrent requests',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fast_vuw_scraper.py courses_2025.csv feedback_results.csv
  python fast_vuw_scraper.py courses_2025.csv feedback_results.csv --concurrent 20
  python fast_vuw_scraper.py courses_2025.csv feedback_results.csv --distance --concurrent 5
        """
    )

    parser.add_argument('input_csv', help='Input CSV file containing course codes')
    parser.add_argument('output_csv', help='Output CSV file for feedback results')
    parser.add_argument('--concurrent', type=int, default=10,
                        help='Maximum concurrent requests (default: 10, recommended: 5-20)')
    parser.add_argument('--distance', action='store_true',
                        help='Also check for distance mode offerings')
    parser.add_argument('--batch-size', type=int, default=100,
                        help='Batch size for processing (default: 100)')
    parser.add_argument('--timeout', type=int, default=30,
                        help='Request timeout in seconds (default: 30)')

    args = parser.parse_args()

    # Read courses from CSV
    try:
        with open(args.input_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            courses = list(reader)
    except FileNotFoundError:
        logger.error(f"Input file not found: {args.input_csv}")
        sys.exit(1)

    # Run scraper
    async with FastFeedbackScraper(max_concurrent=args.concurrent, timeout=args.timeout) as scraper:
        try:
            await scraper.scrape_all_courses_async(
                courses,
                args.output_csv,
                check_distance=args.distance,
                batch_size=args.batch_size
            )
        except KeyboardInterrupt:
            logger.info("Scraping interrupted by user")
            if scraper.results:
                scraper._save_results(scraper.results, args.output_csv)
                logger.info(f"Partial results saved to {args.output_csv}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            sys.exit(1)


def main():
    """Entry point"""
    asyncio.run(main_async())


if __name__ == "__main__":
    main()