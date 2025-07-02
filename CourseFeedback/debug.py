#!/usr/bin/env python3
"""
Fixed parser based on the exact HTML structure from the example
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import sys


def parse_feedback_fixed(letter_code: str, number_code: str):
    """Parse feedback with fixed logic based on actual HTML"""

    url = "http://www.cad.vuw.ac.nz/feedback/feedback_display.php"

    data = {
        'course_code': letter_code,
        'course_number': number_code,
        'courseFormSubmit': 'Submit'
    }

    print(f"\nParsing {letter_code}{number_code} with fixed parser")
    print("=" * 60)

    try:
        response = requests.post(url, data=data, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find the feedback table
        table = soup.find('table', class_='generaltable')
        if not table:
            print("No feedback table found!")
            return None

        feedback_data = {
            'course_code': f"{letter_code}{number_code}",
        }

        rows = table.find_all('tr')
        print(f"Found {len(rows)} rows")

        # Parse each row
        for i, row in enumerate(rows):
            cells = row.find_all('td')

            if len(cells) >= 3:
                # Get text content
                cell0_text = cells[0].get_text(strip=True)
                cell1_text = cells[1].get_text(strip=True)

                # For the third cell, we need to handle the nested structure
                # Get all text nodes, not just the top level
                cell2_lines = []
                for string in cells[2].stripped_strings:
                    cell2_lines.append(string)

                # Join the lines to get full text
                cell2_text = ' '.join(cell2_lines)

                # Debug output for cells that might be questions
                if cell2_text and (cell2_text[0].isdigit() or cell2_text.startswith('Q')):
                    print(f"\nRow {i}:")
                    print(f"  Cell 0: '{cell0_text}'")
                    print(f"  Cell 1: '{cell1_text}'")
                    print(f"  Cell 2: '{cell2_text[:100]}...'")

                # Check for course info
                if 'student_feedback_result' in cells[1].get('class', []):
                    if cells[1].find('b') and ' ' in cell1_text:
                        # This is the course year row
                        feedback_data['course_year'] = cell1_text.split()[-1]
                        feedback_data['faculty'] = cell0_text
                    elif 'Number of responses' in cell2_text:
                        feedback_data['num_responses'] = cell1_text
                    elif 'Number enrolled' in cell2_text:
                        feedback_data['num_enrolled'] = cell1_text

                # Check for questions - look for Q followed by digit and colon
                question_match = re.match(r'Q(\d+):\s*(.+)', cell2_text)
                if question_match:
                    q_num = question_match.group(1)
                    print(f"  -> Found Question {q_num}")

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

        print("\n" + "-" * 60)
        print("Extracted Data:")
        print(json.dumps(feedback_data, indent=2))

        # Count questions
        questions_found = sum(1 for key in feedback_data.keys() if 'question_' in key and '_text' in key)
        print(f"\nQuestions found: {questions_found}")

        return feedback_data

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    if len(sys.argv) < 3:
        print("Usage: python fixed_parser.py LETTER_CODE NUMBER_CODE")
        print("Example: python fixed_parser.py COMP 102")
        sys.exit(1)

    letter_code = sys.argv[1]
    number_code = sys.argv[2]

    parse_feedback_fixed(letter_code, number_code)


if __name__ == "__main__":
    main()