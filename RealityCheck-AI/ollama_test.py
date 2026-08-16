import ollama

response = ollama.chat(
    model="qwen2.5-coder:1.5b",
    messages=[
        {
            "role": "user",
            "content": "Explain what an API is in one simple sentence."
        }
    ]
)

print(response["message"]["content"])