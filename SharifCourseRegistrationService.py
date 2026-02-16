import asyncio
import aiohttp
import json
import sys
from typing import List, Dict, Tuple

Payload = Dict[str, object]
def collect_courses() -> List[Payload]:
    """
    Collects multiple courses from user input.
    Returns a list of payload dictionaries.
    """
    courses: List[Payload] = []
    try:
        num_courses = int(input("How many courses? ").strip())
    except ValueError:
        print("Invalid number. Exiting.")
        sys.exit(1)

    for i in range(num_courses):
        print(f"\nPayload {i + 1}:")
        action = input("  Action (add/ remove): ").strip()
        course_id_group = input("  CourseID-Group: ").strip()
        try:
            units = int(input("  Units: ").strip())
        except ValueError:
            print("Units must be an integer. Exiting.")
            sys.exit(1)

        courses.append({
            "action": action,
            "course": course_id_group,
            "units": units
        })
    return courses

def display_summary(courses: List[Payload]) -> None:
    """
    Displays a summary of courses for final confirmation.
    """
    print("\n=== SUMMARY OF REQUESTS TO BE SENT ===")
    for idx, payload in enumerate(courses, start=1):
        print(
            f"{idx}. Action={payload['action']}, "
            f"CourseID-Group={payload['course']}, Units={payload['units']}"
        )

def confirm_sending() -> bool:
    """
    Prompts the user for final confirmation.
    Returns True if user confirms, False otherwise.
    """
    confirmation = input("\nSend ALL requests now? (yes/no): ").strip().lower()
    return confirmation in ("yes", "y")

async def send_payload(session: aiohttp.ClientSession, url: str, headers: dict, payload: Payload, index: int) -> Tuple[int, int, str]:
    """
    Sends a single POST request asynchronously.
    Returns a tuple: (index, HTTP status code, response text)
    """
    async with session.post(url, headers=headers, data=json.dumps(payload)) as response:
        response_text = await response.text()
        return index, response.status, response_text

async def send_all_courses(url: str, headers: dict, courses: List[Payload]) -> None:
    """
    Sends all courses asynchronously and prints results.
    """
    async with aiohttp.ClientSession() as session:
        tasks = [
            send_payload(session, url, headers, payload, idx + 1)
            for idx, payload in enumerate(courses)
        ]
        results = await asyncio.gather(*tasks)

        print("\n=== RESPONSES ===")
        for idx, status, text in results:
            print(f"[{idx}] Status: {status} | Response: {text}")

def main() -> None:
    """
    Main program flow: collect input, confirm, and send async requests.
    """
    auth_token = input("Authorization token: ").strip()
    courses = collect_courses()
    display_summary(courses)

    if not confirm_sending():
        print("Aborted. No requests were sent.")
        sys.exit(0)

    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Referer": "https://my.edu.sharif.edu/courses/offered",
        "Content-Type": "application/json",
        "Authorization": auth_token,
        "Origin": "https://my.edu.sharif.edu",
        "Connection": "keep-alive",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "Priority": "u=0",
        "TE": "trailers"
    }
    url = "https://my.edu.sharif.edu/api/reg"
    asyncio.run(send_all_courses(url, headers, courses))

if __name__ == "__main__":
    main()
