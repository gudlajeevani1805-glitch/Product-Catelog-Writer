import os
import re
import json

import streamlit as st
import pandas as pd
from groq import Groq
from dotenv import load_dotenv


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Product Catalogue Description Writer",
    page_icon="🛍️",
    layout="wide"
)

st.title("🛍️ Product Catalogue Description Writer")

st.write(
    "Generate product titles, descriptions and search keywords "
    "using AI and your product CSV file."
)


# --------------------------------------------------
# 2. LOAD GROQ API KEY
# --------------------------------------------------

load_dotenv()

try:
    GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", None)
except Exception:
    GROQ_API_KEY = None

if not GROQ_API_KEY:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("Groq API key not found. Add it to your .env file.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

MODEL_NAME = "openai/gpt-oss-120b"


# --------------------------------------------------
# 3. REQUIRED CSV COLUMNS
# --------------------------------------------------

REQUIRED_COLUMNS = [
    "product_id",
    "category",
    "brand",
    "material",
    "color",
    "size",
    "price",
    "features"
]

PROMPT_COLUMNS = [
    "category",
    "brand",
    "material",
    "color",
    "size",
    "price",
    "features"
]

RISKY_WORDS = [
    "secure",
    "securely",
    "secures",
    "securing",
    "ample",
    "refined",
    "stylish",
    "elegant",
    "perfect",
    "ideal",
    "durable",
    "comfortable",
    "attention to detail"
]


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def count_words(text):
    return len(str(text).split())


def count_characters(text):
    return len(str(text))


def clean_value(value):

    if pd.isna(value):
        return ""

    if isinstance(value, float) and value.is_integer():
        value = int(value)

    return str(value).strip()


def has_placeholder(product):

    return any(
        "[" in clean_value(product.get(column, ""))
        for column in PROMPT_COLUMNS
    )


def find_unsupported_words(text, product):

    source = " ".join(
        clean_value(product.get(column, ""))
        for column in PROMPT_COLUMNS
    ).lower()

    text = text.lower()

    # Common product claims that must be supported by CSV data
    product_claims = [
        "laptop sleeve",
        "20-litre capacity",
        "20 litre capacity",
        "20l capacity",
        "adjustable straps",
        "padded back panel",
        "side pockets",
        "top carry handle",
        "waterproof",
        "water-resistant",
        "scratch-resistant",
        "shockproof",
        "extra compartments",
        "multiple compartments",
        "heavy-duty",
        "long-lasting"
    ]

    unsupported = []

    for claim in product_claims:

        if claim in text and claim not in source:
            unsupported.append(claim)

    # Check previously identified risky words
    for word in RISKY_WORDS:

        if (
            re.search(rf"\b{re.escape(word)}\b", text)
            and not re.search(rf"\b{re.escape(word)}\b", source)
        ):
            unsupported.append(word)

    return list(set(unsupported))


def insufficient_result(message):

    return {
        "title": "Insufficient information",
        "description": "INSUFFICIENT_PRODUCT_INFORMATION",
        "keywords": [],
        "status": "Insufficient information",
        "error": message
    }


def has_enough_information(product):

    category = clean_value(product.get("category", ""))
    brand = clean_value(product.get("brand", ""))

    other_attributes = [
        "material",
        "color",
        "size",
        "price",
        "features"
    ]

    available_attributes = [
        name for name in other_attributes
        if clean_value(product.get(name, ""))
    ]

    return (
        bool(category)
        and bool(brand)
        and len(available_attributes) >= 2
    )


# --------------------------------------------------
# 5. CREATE AI PROMPT
# --------------------------------------------------

def create_prompt(product, selected_tone):

    product_data = {}

    for column in PROMPT_COLUMNS:

        value = clean_value(product.get(column, ""))

        if value:
            product_data[column] = value

    prompt = f"""
You are a professional e-commerce product catalogue writer.

Create:
1. One product title.
2. One product description.
3. Exactly five search keywords.

PRODUCT INFORMATION:
{json.dumps(product_data, ensure_ascii=False)}

WRITING TONE:
{selected_tone}

FACTUAL ACCURACY RULES:

1. Use only information explicitly provided in the product data.
2. Never invent benefits, quality claims or additional features.
3. Do not assume product usage or target audience.
4. Do not assume comfort, durability or performance.
5. Every factual statement must be supported by the data.
6. Do not infer qualities from the category, brand, material,
   colour, size or price.
7. Do not add generic marketing sentences.
8. Do not repeat information just to increase word count.
9. Do not use meaningless filler sentences.
10. The writing tone must not introduce new product claims.

TITLE REQUIREMENTS:

- Maximum 70 characters including spaces.
- Keep the title concise and factual.

DESCRIPTION REQUIREMENTS:

- Must contain 60 to 90 words.
- Use clear, natural sentences.
- Include only supplied product information.
- Avoid unnecessary repetition.
- Never invent information to reach the word count.

If a factual 60–90 word description cannot be written
without repetition or invention, return:

Title: Insufficient information
Description: INSUFFICIENT_PRODUCT_INFORMATION
Keywords: []

KEYWORD REQUIREMENTS:

- Exactly five distinct keywords.
- Every keyword must be supported by the product data.
- Include the product category as one keyword.
- Avoid unsupported promotional words.

Return a JSON object containing:
title, description and keywords.
"""

    return prompt


# --------------------------------------------------
# 6. GENERATE PRODUCT CONTENT USING GROQ
# --------------------------------------------------

def generate_description(product, selected_tone):

    if has_placeholder(product):

        return insufficient_result(
            "Product data contains placeholder text in brackets. "
            "Please update the CSV."
        )

    if not has_enough_information(product):

        return insufficient_result(
            "The product does not contain enough attributes."
        )

    prompt = create_prompt(product, selected_tone)

    try:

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
                    "name": "product_description",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string"
                            },
                            "description": {
                                "type": "string"
                            },
                            "keywords": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                }
                            }
                        },
                        "required": [
                            "title",
                            "description",
                            "keywords"
                        ],
                        "additionalProperties": False
                    }
                }
            }
        )

        response_text = response.choices[0].message.content

        if not response_text:

            raise ValueError(
                "AI returned an empty response."
            )

        result = json.loads(response_text)

        if not isinstance(result, dict):

            raise ValueError(
                "AI response must be a JSON object."
            )

        title = str(
            result.get("title", "")
        ).strip()

        description = str(
            result.get("description", "")
        ).strip()

        keywords = result.get("keywords", [])

        # Check insufficient information response

        if description == "INSUFFICIENT_PRODUCT_INFORMATION":

            return insufficient_result(
                "Not enough information for a factual "
                "60–90 word description. Add verified attributes."
            )

        # Validate title

        if not title:

            raise ValueError(
                "AI returned an empty title."
            )

        if count_characters(title) > 70:

            raise ValueError(
                "Title exceeds 70 characters."
            )

        # Validate description

        if not description:

            raise ValueError(
                "AI returned an empty description."
            )

        word_count = count_words(description)

        if word_count < 60 or word_count > 90:

            raise ValueError(
                f"Description contains {word_count} words. "
                "Required: 60–90 words."
            )

        # Validate keywords

        if not isinstance(keywords, list):

            raise ValueError(
                "Keywords must be returned as a list."
            )

        keywords = [
            str(keyword).strip()
            for keyword in keywords
            if str(keyword).strip()
        ]

        if len(keywords) != 5:

            raise ValueError(
                "Exactly five keywords are required."
            )

        if len(set(k.lower() for k in keywords)) != 5:

            raise ValueError(
                "Keywords must be distinct."
            )

        # Check a limited list of possible unsupported claims

        all_text = " ".join(
            [title, description] + keywords
        )

        found = find_unsupported_words(
            all_text,
            product
        )

        if found:

            raise ValueError(
                "Possible unsupported claims detected: "
                + ", ".join(found)
            )

        return {
            "title": title,
            "description": description,
            "keywords": keywords,
            "status": "Success",
            "error": ""
        }

    except json.JSONDecodeError:

        return {
            "title": "",
            "description": "",
            "keywords": [],
            "status": "Failed",
            "error": "AI returned invalid JSON."
        }

    except Exception as e:

        return {
            "title": "",
            "description": "",
            "keywords": [],
            "status": "Failed",
            "error": str(e)
        }


# --------------------------------------------------
# 7. UPLOAD OR LOAD CSV
# --------------------------------------------------

st.header("1. Upload Product CSV")

uploaded_file = st.file_uploader(
    "Upload your product CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:

        df = pd.read_csv(uploaded_file)

    except Exception as e:

        st.error(f"Unable to read CSV file: {e}")
        st.stop()

else:

    if os.path.exists("products.csv"):

        try:

            df = pd.read_csv("products.csv")

            st.info(
                "Using the sample products.csv file."
            )

        except Exception as e:

            st.error(f"Unable to read products.csv: {e}")
            st.stop()

    else:

        st.info("Upload a CSV file to get started.")
        st.stop()


# --------------------------------------------------
# 8. VALIDATE CSV
# --------------------------------------------------

st.header("2. Validate Product Data")

missing_columns = [
    column for column in REQUIRED_COLUMNS
    if column not in df.columns
]

if missing_columns:

    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )

    st.stop()

if df.empty:

    st.error("The uploaded CSV file is empty.")
    st.stop()

if len(df) < 60:

    st.warning(
        f"Your CSV has {len(df)} rows. "
        "The assignment requires at least 60 product rows."
    )

else:

    st.success(
        f"CSV validation successful. Total products: {len(df)}"
    )

df = df[REQUIRED_COLUMNS].copy()

st.subheader("Product Data Preview")

st.dataframe(
    df.head(10),
    use_container_width=True
)


# --------------------------------------------------
# 9. PRODUCT SUMMARY
# --------------------------------------------------

st.header("3. Product Summary")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total Products",
        len(df)
    )

with col2:

    st.metric(
        "Total Categories",
        df["category"].nunique()
    )

with col3:

    price_values = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    average_price = price_values.mean()

    st.metric(
        "Average Price",
        f"₹{average_price:.2f}"
        if pd.notna(average_price)
        else "Not available"
    )


# --------------------------------------------------
# 10. FILTER PRODUCTS
# --------------------------------------------------

st.header("4. Filter Products")

categories = sorted(
    df["category"].dropna().astype(str).unique().tolist()
)

selected_categories = st.multiselect(
    "Select product categories",
    categories,
    default=categories
)

filtered_df = df[
    df["category"].astype(str).isin(selected_categories)
].copy()

st.write(
    f"Products after filtering: {len(filtered_df)}"
)


# --------------------------------------------------
# 11. MISSING ATTRIBUTE CHECK
# --------------------------------------------------

st.header("5. Missing Product Attributes")

missing_report = []

for _, row in df.iterrows():

    missing_attributes = []

    for column in PROMPT_COLUMNS:

        if not clean_value(row[column]):

            missing_attributes.append(column)

    if missing_attributes:

        missing_report.append({

            "product_id": row["product_id"],

            "missing_attributes": ", ".join(
                missing_attributes
            )

        })

if missing_report:

    st.warning(
        f"{len(missing_report)} products have missing attributes."
    )

    st.dataframe(
        pd.DataFrame(missing_report),
        use_container_width=True
    )

else:

    st.success(
        "No missing product attributes found."
    )


# --------------------------------------------------
# 12. SELECT WRITING TONE
# --------------------------------------------------

st.header("6. Select Writing Tone")

selected_tone = st.radio(
    "Choose a description tone:",
    ["Premium", "Friendly"],
    horizontal=True
)


# --------------------------------------------------
# 13. GENERATE FOR ONE PRODUCT
# --------------------------------------------------

st.header("7. Generate Content for One Product")

product_ids = (
    filtered_df["product_id"].astype(str).tolist()
)

if product_ids:

    selected_product_id = st.selectbox(
        "Select Product ID",
        product_ids
    )

    if st.button("Generate Product Content"):

        selected_product = filtered_df[
            filtered_df["product_id"].astype(str)
            == selected_product_id
        ].iloc[0]

        with st.spinner(
            "Generating product content..."
        ):

            result = generate_description(
                selected_product,
                selected_tone
            )

        if result["status"] == "Success":

            st.success(
                "Content generated successfully!"
            )

            st.subheader(
                "Generated Product Title"
            )

            st.write(result["title"])

            st.caption(
                f"Title characters: "
                f"{count_characters(result['title'])}/70"
            )

            st.subheader(
                "Generated Description"
            )

            st.write(result["description"])

            st.caption(
                f"Description words: "
                f"{count_words(result['description'])} "
                "(required: 60–90)"
            )

            st.subheader(
                "Search Keywords"
            )

            st.write(
                ", ".join(result["keywords"])
            )

        else:

            st.warning(result["error"])

else:

    st.info(
        "No products available for the selected categories."
    )


# --------------------------------------------------
# 14. BULK CONTENT GENERATION
# --------------------------------------------------

st.header("8. Generate Content for All Filtered Products")

if st.button("Generate Bulk Product Content"):

    if filtered_df.empty:

        st.warning(
            "No products available for bulk generation."
        )

    else:

        results = []

        progress_bar = st.progress(0)

        status_text = st.empty()

        total_products = len(filtered_df)

        for index, (_, product) in enumerate(
            filtered_df.iterrows()
        ):

            status_text.write(
                f"Generating product {index + 1} "
                f"of {total_products}..."
            )

            result = generate_description(
                product,
                selected_tone
            )

            results.append({

                "product_id": product["product_id"],

                "category": product["category"],

                "brand": product["brand"],

                "original_price": product["price"],

                "generated_title": result["title"],

                "generated_description": (
                    result["description"]
                ),

                "keywords": ", ".join(
                    result["keywords"]
                ),

                "title_characters": (
                    count_characters(result["title"])
                    if result["status"] == "Success"
                    else 0
                ),

                "description_words": (
                    count_words(result["description"])
                    if result["status"] == "Success"
                    else 0
                ),

                "status": result["status"],

                "error": result["error"]

            })

            progress_bar.progress(
                (index + 1) / total_products
            )

        results_df = pd.DataFrame(results)

        st.session_state["generated_results"] = results_df

        status_text.success(
            "Bulk generation completed!"
        )


# --------------------------------------------------
# 15. DISPLAY RESULTS AND COUNTS
# --------------------------------------------------

if "generated_results" in st.session_state:

    st.header("9. Generated Product Results")

    results_df = st.session_state[
        "generated_results"
    ]

    success_count = (
        results_df["status"] == "Success"
    ).sum()

    insufficient_count = (
        results_df["status"] == "Insufficient information"
    ).sum()

    failed_count = (
        results_df["status"] == "Failed"
    ).sum()

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Successful Products",
            success_count
        )

    with col2:

        st.metric(
            "Insufficient Information",
            insufficient_count
        )

    with col3:

        st.metric(
            "Failed Products",
            failed_count
        )

    st.dataframe(
        results_df,
        use_container_width=True
    )

    st.subheader(
        "Before and After Comparison"
    )

    original_df = df.copy()

    original_df["product_id"] = (
        original_df["product_id"].astype(str)
    )

    generated_df = results_df[[
        "product_id",
        "generated_title",
        "generated_description",
        "status"
    ]].copy()

    generated_df["product_id"] = (
        generated_df["product_id"].astype(str)
    )

    st.dataframe(
        original_df.merge(
            generated_df,
            on="product_id"
        ),
        use_container_width=True
    )


# --------------------------------------------------
# 16. DOWNLOAD GENERATED CSV
# --------------------------------------------------

if "generated_results" in st.session_state:

    st.header("10. Download Results")

    csv_data = st.session_state[
        "generated_results"
    ].to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Generated Product CSV",
        data=csv_data,
        file_name="generated_product_catalogue.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# END OF APPLICATION
# --------------------------------------------------

st.divider()

st.caption(
    "Product Catalogue Description Writer | "
    "Powered by Streamlit and Groq"
)