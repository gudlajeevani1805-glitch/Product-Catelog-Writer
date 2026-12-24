# AI Coding – Product Catalogue Description Writer

## 1. Objective

To demonstrate how AI assistance was used during the development and debugging of the Product Catalogue Description Writer application.

## 2. Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- GitHub

## 3. AI-Assisted Coding

AI assistance was used to understand and develop Python code for the Streamlit application.

Example: Sending a request to the Groq API to generate product content.

```python
from groq import Groq
import os

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL_NAME = "openai/gpt-oss-120b"

response = client.chat.completions.create(
    model=MODEL_NAME,
    messages=[
        {
            "role": "user",
            "content": "Generate product content."
        }
    ],
    temperature=0.2
)

print(response.choices[0].message.content)
```

## 4. Bug Identified

**Problem:** The previously used model name `llama-3.3-70b-versatile` was no longer accessible through the API.

**Error:** The application could not successfully generate content using the unavailable model.

## 5. Bug Fix

The model configuration was updated to use the available model:

`openai/gpt-oss-120b`

The application was tested again to verify that the AI content generation feature worked.

## 6. Result

- Resolved the model availability issue.
- Restored AI content generation.
- Successfully tested the Generate Product Content feature.

## 7. Learning Outcome

I learned how to use AI assistance for Python development, understand API-related errors, update model configurations and test an AI-powered application.
