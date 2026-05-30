from openai import OpenAI
from config import API_KEY, BASE_URL, MODEL, TEMPERATURE_GENERATION, MAX_TOKENS

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def call_deepseek(system_prompt, user_prompt, temperature=None):
    """调用DeepSeek API"""
    if temperature is None:
        temperature = TEMPERATURE_GENERATION
    
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=temperature,
        max_tokens=MAX_TOKENS
    )
    return response.choices[0].message.content