import json
import requests
import time

def upload_data():
    # API base URL - change this to your actual API URL
    BASE_URL = "https://agapedjango.onrender.com/api"  # Updated endpoint

    # First, test the API connection
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"API test response: {response.status_code}")
        print(f"Available endpoints: {response.text if response.status_code == 200 else 'Not available'}")
    except requests.exceptions.RequestException as e:
        print(f"API connection test failed: {str(e)}")

    # Try multiple possible locations of the JSON file
    possible_paths = [
        'agape/all_data.json',
        'all_data.json',
        'quiz/all_data.json',
        'c:/Users/Minhaj Noushad/Desktop/agapeoff/agape/all_data.json'
    ]
    
    # Try to find and read the JSON file
    data = None
    for path in possible_paths:
        try:
            print(f"Trying to read from {path}")
            with open(path, 'r') as file:
                data = json.load(file)
                print(f"Successfully read data from {path}")
                break
        except FileNotFoundError:
            print(f"File not found: {path}")
            continue
        except json.JSONDecodeError as e:
            print(f"Invalid JSON in {path}: {str(e)}")
            continue
    
    if data is None:
        raise FileNotFoundError("Could not find or read all_data.json in any of the expected locations")

    # Extract questions and options
    questions = [item for item in data if item['model'] == 'quiz.question']
    options = [item for item in data if item['model'] == 'quiz.option']

    # Dictionary to map old question IDs to new ones
    question_id_map = {}

    print("Uploading questions...")
    for question in questions:
        question_data = {
            "text": question['fields']['text']
        }
        try:
            response = requests.post(f"{BASE_URL}/questions/", json=question_data)
            response.raise_for_status()
            
            # Store the mapping between old and new question IDs
            old_id = question['pk']
            new_id = response.json()['id']
            question_id_map[old_id] = new_id
            print(f"✓ Uploaded question: {question_data['text'][:50]}...")
            
            # Add a small delay to respect rate limits
            time.sleep(0.5)
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to upload question: {str(e)}")
            continue

    print("\nUploading options...")
    for option in options:
        # Map the old question ID to the new one
        old_question_id = option['fields']['question']
        new_question_id = question_id_map.get(old_question_id)
        
        if new_question_id is None:
            print(f"✗ Skipping option: Could not find mapped question ID for {old_question_id}")
            continue

        option_data = {
            "question": new_question_id,
            "text": option['fields']['text'],
            "openness": option['fields']['openness'],
            "conscientiousness": option['fields']['conscientiousness'],
            "extraversion": option['fields']['extraversion'],
            "agreeableness": option['fields']['agreeableness'],
            "emotional_stability": option['fields']['emotional_stability']
        }

        try:
            response = requests.post(f"{BASE_URL}/options/", json=option_data)
            response.raise_for_status()
            print(f"✓ Uploaded option: {option_data['text'][:50]}...")
            
            # Add a small delay to respect rate limits
            time.sleep(0.5)
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to upload option: {str(e)}")
            continue

    print("\nUpload complete!")

if __name__ == "__main__":
    print("Starting data upload process...")
    upload_data()