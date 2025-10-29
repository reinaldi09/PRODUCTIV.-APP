import os
import google.generativeai as genai

def generate_priority_task():

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'storage', 'prompts', 'prioritasAI.txt')

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # Membuat model dengan system prompt
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_prompt
    )

    return model

def generate_task():

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'storage', 'prompts', 'generate_task.txt')

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # Membuat model dengan system prompt
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_prompt
    )

    return model

def generate_profile_update():

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'storage', 'prompts', 'profile_update.txt')

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # Membuat model dengan system prompt
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_prompt
    )

    return model
