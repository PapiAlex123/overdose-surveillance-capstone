import ollama

response = ollama.chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "user",
            "content": "Explain what an AI investigation agent is in 3 simple sentences."
        }
    ]
)

print(response["message"]["content"])