# AI-44 Product Catalogue Description Writer

## Project Overview

The AI-44 Product Catalogue Description Writer is a Generative AI application that creates product titles, product descriptions, and SEO keywords from uploaded CSV files.

The application uses Python, Streamlit, and Groq API to generate product catalogue content in two tones: Premium and Friendly.

## Objectives

- Generate product titles with a maximum of 70 characters.
- Generate product descriptions between 60 and 90 words.
- Generate 5 search keywords for each product.
- Support Premium and Friendly writing tones.
- Validate uploaded CSV files.
- Identify missing product information.
- Reduce unsupported product claims through factuality checks.

## Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- GPT-OSS-120B model

## Dataset

The application accepts CSV files containing the following columns:

- product_id
- category
- brand
- material
- color
- size
- price
- features

The features column contains semicolon-separated product features.

## Application Workflow

1. Upload a product CSV file.
2. Validate the required columns.
3. Preview the uploaded product data.
4. Select a product and writing tone.
5. Generate the product title, description, and keywords using Groq API.
6. Review generated content and validation results.
7. Download the generated product catalogue as a CSV file.

## Key Features

- CSV file upload and preview.
- Product information validation.
- Premium and Friendly tones.
- AI-generated product titles and descriptions.
- SEO keyword generation.
- Description length validation.
- Product factuality checks.
- Bulk product content generation.
- CSV download functionality.

## Testing

Testing was performed using product records from the sample dataset.

The test log records:
- CSV validation tests.
- Product description generation tests.
- Tone selection tests.
- Missing information tests.
- API response errors.
- Unsupported product claim detection.

Testing is ongoing. Refer to `test-log.md` for the recorded results and limitations.

## Responsible AI and Limitations

The application is designed to generate content using the attributes supplied in the CSV file.

Python validation checks title length, description word count, keyword count, and selected unsupported claims.

The factuality checker uses selected known claims and may not detect every unsupported statement. Manual verification against the original product data is still necessary.

The application should not invent product specifications when information is insufficient.

## Installation and Setup

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Product-Catelog-Writer
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file and add your Groq API key:

```text
GROQ_API_KEY=your_groq_api_key
```

Never upload your actual `.env` file or API key to GitHub.

Run the application:

```bash
python -m streamlit run app.py
```

## Future Improvements

- Improve factuality validation.
- Expand testing across different product categories.
- Improve handling of products with insufficient information.
- Deploy the application using Streamlit Community Cloud.

## Author

Generative AI Project – AI-44

**Project:** Product Catalogue Description Writer