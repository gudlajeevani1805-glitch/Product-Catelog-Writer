# AI Coding Example – Product Catalogue Description Writer

## 1. Project Overview
The Product Catalogue Description Writer uses Generative AI to generate product titles, descriptions, and keywords based on user-provided product information.

## 2. AI Coding Implementation

The project uses Python and the Groq API to generate structured product content.

### Actual Code Approach

```python
response = client.chat.completions.create(
    model=MODEL_NAME,
    messages=[
        {
            "role": "system",
            "content": (
                "Generate product catalogue content. "
                "Follow the supplied JSON schema exactly. "
                "Do not include Markdown or additional text."
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0.2,
    max_completion_tokens=1500,
    response_format={
        "type": "json_schema",
        "json_schema": {
            # Project's defined product description schema
        }
    }
)
```

*Note: This is a shortened representation of the actual implementation. The complete JSON schema is defined in app.py.*

## 3. Bug Identified and Fixed

During development, the initially selected Groq model was no longer accessible.

### Fix
Updated the model configuration to:

`openai/gpt-oss-120b`

This helped restore AI content generation.

## 4. Testing
- Tested the application using product information.
- Verified AI-generated product content.
- Checked title, description and keyword generation.
- Confirmed that the application runs successfully.

## 5. Learning Outcomes
- Learned how to integrate an AI API with Python.
- Understood system and user prompts.
- Learned structured JSON output.
- Practised debugging and model configuration.
- Improved understanding of AI-powered application development.
