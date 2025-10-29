import os
from openai import OpenAI

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=os.getenv("OPENROUTER_API_KEY"),
)

def generate_priority_task():
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'storage', 'prompts', 'prioritasAI.txt')

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # Membuat model dengan system prompt
    class model:
        def __init__(self, system_prompt):
            self.system_prompt = system_prompt

        def generate_content(self, content):
            completion = client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "<YOUR_SITE_URL>",
                    "X-Title": "<YOUR_SITE_NAME>",
                },
                extra_body={},
                model="meta-llama/llama-4-maverick:free",
                messages=[
                    {
                        "role": "system",
                        "content": self.system_prompt
                    },
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            )
            # Create a response object similar to Gemini's
            class Response:
                def __init__(self, text):
                    self.text = text

            return Response(completion.choices[0].message.content)

    return model(system_prompt)

def generate_task():
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'storage', 'prompts', 'generate_task.txt')

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # Membuat model dengan system prompt
    class model:
        def __init__(self, system_prompt):
            self.system_prompt = system_prompt

        def generate_content(self, content):
            completion = client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "<YOUR_SITE_URL>",
                    "X-Title": "<YOUR_SITE_NAME>",
                },
                extra_body={},
                model="meta-llama/llama-4-maverick:free",
                messages=[
                    {
                        "role": "system",
                        "content": self.system_prompt
                    },
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            )
            # Create a response object similar to Gemini's
            class Response:
                def __init__(self, text):
                    self.text = text

            return Response(completion.choices[0].message.content)

    return model(system_prompt)

def generate_profile_update():
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'storage', 'prompts', 'profile_update.txt')

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    # Membuat model dengan system prompt
    class model:
        def __init__(self, system_prompt):
            self.system_prompt = system_prompt

        def generate_content(self, content):
            completion = client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "<YOUR_SITE_URL>",
                    "X-Title": "<YOUR_SITE_NAME>",
                },
                extra_body={},
                model="meta-llama/llama-4-maverick:free",
                messages=[
                    {
                        "role": "system",
                        "content": self.system_prompt
                    },
                    {
                        "role": "user",
                        "content": content
                    }
                ]
            )
            # Create a response object similar to Gemini's
            class Response:
                def __init__(self, text):
                    self.text = text

            return Response(completion.choices[0].message.content)

    return model(system_prompt)
