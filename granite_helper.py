import requests
import json

# ✅ IBM Credentials
API_KEY = "aiyp9Twp66Eo7h_8WlKj9XbFsm9KRrNWdZl8Ri_0fzX0"  # Replace with your actual API key
PROJECT_ID = "9695be06-d15e-4e6b-a60a-7c30599cd7cd"      # Replace with your actual Project ID
URL = "https://au-syd.ml.cloud.ibm.com/ml/v1/text/generation?version=2023-05-29"  # Generation endpoint

# ✅ Get IAM Token
def get_token():
    token_url = "https://iam.cloud.ibm.com/identity/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "apikey": API_KEY,
        "grant_type": "urn:ibm:params:oauth:grant-type:apikey"
    }
    response = requests.post(token_url, headers=headers, data=data)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        print("Error fetching token:", response.text)
        return None

# ✅ Function to Generate Fitness Plan
def ask_granite(prompt, duration):
    token = get_token()
    if not token:
        return "Error: Unable to fetch IAM token."

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }

    # ✅ Adaptive Prompt Based on Duration
    if int(duration) > 30:
        full_prompt = f"""
You are a certified fitness and nutrition coach. Generate a personalized {duration}-day (approx. {int(duration)//7} weeks) plan.

Guidelines:
- Summarize into weekly blocks (Week 1, Week 2, ...), not daily details.
- Each week should include:
    * Workout theme (e.g., strength, cardio, flexibility)
    * 5-6 workout days, 1-2 rest days
    * Variations to avoid monotony
- Include a weekly diet guide:
    * Example meals for breakfast, lunch, dinner + snacks
    * Tips for hydration and recovery
- Provide **Things to Avoid**
- Format with headings: **Week 1**, **Workout Plan**, **Diet Plan**, **Things to Avoid**
- Keep it concise, clear, motivational.

Goal: {prompt}

Start with: "Here’s your personalized {int(duration)//7}-week roadmap:"
"""
    else:
        full_prompt = f"""
You are a certified fitness and nutrition coach. Generate a {duration}-day plan.

Include:
- Daily workout (1 session per day, not multiple)
- Balanced meals for breakfast, lunch, dinner + snacks
- Hydration & lifestyle tips
- Things to avoid
Use clear headings like **Day 1**, **Day 2**.

Goal: {prompt}

Start with: "Here’s your personalized {duration}-day plan:"
"""

    payload = {
        "model_id": "ibm/granite-13b-instruct-v2",  # Model
        "input": full_prompt,
        "parameters": {
            "decoding_method": "sample",
            "max_new_tokens": 1800,
            "min_new_tokens": 400,
            "temperature": 0.7,
            "repetition_penalty": 1.1,
            "stop_sequences": []
        },
        "project_id": PROJECT_ID
    }

    response = requests.post(URL, headers=headers, data=json.dumps(payload))

    print("Status Code:", response.status_code)
    print("Raw Response:", response.text)

    if response.status_code == 200:
        try:
            result = response.json()
            if "results" in result and len(result["results"]) > 0:
                return result["results"][0].get("generated_text", "No response text.")
            else:
                return f"No results key: {result}"
        except Exception as e:
            return f"Error parsing JSON: {e}"
    else:
        return f"API Error: {response.status_code}, {response.text}"
