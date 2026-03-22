import ollama

MODEL_NAME = 'llama3.2:1b'
response = ollama.chat(model=MODEL_NAME, messages=[
  {
    'role': 'system',
    'content': 'you are technology guide. Respond to user queries in less than 50 Words. Try to answer in one or two sentenses only.'
  },
  {
    'role': 'user',
    'content': 'best coding language for llm?',
  },
])
print(response)
print(response['message']['content'])

