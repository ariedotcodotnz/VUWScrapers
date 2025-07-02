#!/usr/bin/env python3
"""
Course Scraper CLI Script
Scrapes course information from Victoria University course catalog
and saves to CSV files by year.
"""

import argparse
import csv
import re
import sys
from datetime import datetime
from typing import Dict, List, Tuple

import requests
from bs4 import BeautifulSoup


def parse_course_code(course_code: str) -> Tuple[str, str]:
    """
    Split course code into letter and number parts.
    E.g., "ACCY 130" -> ("ACCY", "130")
    """
    match = re.match(r'([A-Z]+)\s+(\d+)', course_code.strip())
    if match:
        return match.group(1), match.group(2)
    return "", ""


def clean_text(text: str) -> str:
    """Remove extra whitespace and clean up text."""
    return ' '.join(text.split())


def extract_prerequisite_info(coursepoints_text: str) -> Tuple[str, str, str]:
    """
    Extract points, prerequisites, and restrictions from coursepoints text.
    E.g., "15 pts • (P) ACCY 130 (X) ACCY 111, ACCY 115"
    """
    # Extract points
    points_match = re.match(r'(\d+)\s*pts', coursepoints_text)
    points = points_match.group(1) if points_match else ""

    # Extract prerequisites (P)
    prereq_match = re.search(r'\(P\)\s*([^(]*?)(?:\(|$)', coursepoints_text)
    prerequisites = prereq_match.group(1).strip() if prereq_match else ""

    # Extract restrictions (X)
    restrict_match = re.search(r'\(X\)\s*([^(]*?)(?:\(|$)', coursepoints_text)
    restrictions = restrict_match.group(1).strip() if restrict_match else ""

    return points, prerequisites, restrictions


def scrape_courses(year: int) -> List[Dict[str, str]]:
    """
    Scrape courses for a specific year from the Victoria University catalog.
    """
    url = f"https://service-web.wgtn.ac.nz/dotnet2/catprint.aspx?d=all&t={year}"

    print(f"Fetching courses for year {year}...")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching data for year {year}: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    courses = []

    # Find all course entries
    course_ids = soup.find_all('p', class_='courseid')

    for course_id_elem in course_ids:
        course_data = {}

        # Extract course code and split it
        course_code_elem = course_id_elem.find('span', lang='EN-US')
        if course_code_elem:
            full_code = clean_text(course_code_elem.text)
            letter_code, number_code = parse_course_code(full_code)
            course_data['course_code'] = full_code
            course_data['letter_code'] = letter_code
            course_data['number_code'] = number_code

        # Extract course title
        title_elem = course_id_elem.find('span', class_='coursetitle')
        if title_elem:
            title_span = title_elem.find('span', lang='EN-US')
            if title_span:
                # Remove the leading dash if present
                title = clean_text(title_span.text)
                if title.startswith('–'):
                    title = title[1:].strip()
                course_data['title'] = title

        # Find the next sibling elements for this course
        current_elem = course_id_elem.find_next_sibling()
        course_data['description'] = ""
        course_data['points'] = ""
        course_data['prerequisites'] = ""
        course_data['restrictions'] = ""
        course_data['timetable'] = []
        course_data['tutorials'] = ""
        course_data['not_offered'] = ""
        course_data['notes'] = ""

        while current_elem and current_elem.name == 'p':
            class_name = current_elem.get('class', [''])[0]

            if class_name == 'subjectsbody':
                span = current_elem.find('span', lang='EN-US')
                if span:
                    course_data['description'] = clean_text(span.text)

            elif class_name == 'coursepoints':
                span = current_elem.find('span', lang='EN-US')
                if span:
                    coursepoints_text = clean_text(span.text)
                    points, prereqs, restrictions = extract_prerequisite_info(coursepoints_text)
                    course_data['points'] = points
                    course_data['prerequisites'] = prereqs
                    course_data['restrictions'] = restrictions

            elif class_name == 'timetable':
                span = current_elem.find('span', lang='EN-US')
                if span:
                    course_data['timetable'].append(clean_text(span.text))

            elif class_name == 'tutorials':
                span = current_elem.find('span', lang='EN-US')
                if span:
                    course_data['tutorials'] = clean_text(span.text)

            elif class_name == 'notoffered':
                span = current_elem.find('span', lang='EN-US')
                if span:
                    course_data['not_offered'] = clean_text(span.text)

            elif class_name == 'coursenote':
                span = current_elem.find('span', lang='EN-US')
                if span:
                    course_data['notes'] = clean_text(span.text)

            elif class_name in ['courseid', 'subjectarea']:
                # We've reached the next course or subject area
                break

            current_elem = current_elem.find_next_sibling()

        # Join multiple timetable entries with semicolon
        course_data['timetable'] = '; '.join(course_data['timetable'])

        if course_data.get('course_code'):
            courses.append(course_data)

    return courses


def save_to_csv(courses: List[Dict[str, str]], year: int) -> None:
    """
    Save course data to a CSV file for the given year.
    """
    filename = f"courses_{year}.csv"

    if not courses:
        print(f"No courses found for year {year}")
        return

    # Define CSV columns
    fieldnames = [
        'course_code', 'letter_code', 'number_code', 'title', 'description',
        'points', 'prerequisites', 'restrictions', 'timetable', 'tutorials',
        'not_offered', 'notes'
    ]

    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for course in courses:
            # Ensure all fields exist
            row = {field: course.get(field, '') for field in fieldnames}
            writer.writerow(row)

    print(f"Saved {len(courses)} courses to {filename}")


def main():
    """Main function to handle CLI arguments and run the scraper."""
    parser = argparse.ArgumentParser(
        description='Scrape Victoria University course catalog and save to CSV files.'
    )
    parser.add_argument(
        'years_back',
        type=int,
        help='Number of years to go back from current year'
    )
    parser.add_argument(
        '--start-year',
        type=int,
        default=datetime.now().year,
        help='Starting year (default: current year)'
    )

    args = parser.parse_args()

    if args.years_back < 0:
        print("Error: years_back must be non-negative")
        sys.exit(1)

    # Calculate year range
    start_year = args.start_year
    end_year = start_year - args.years_back

    print(f"Scraping courses from {end_year} to {start_year}")
    print("-" * 50)

    # Scrape each year
    for year in range(start_year, end_year - 1, -1):
        courses = scrape_courses(year)
        if courses:
            save_to_csv(courses, year)
        print()

    print("Scraping complete!")


if __name__ == "__main__":
    main()