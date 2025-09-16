"""
Read from Google Sheet, send each uncategorized entry to GPT-1 for categorization,
update sheet with category (Admit Card / Job Notification / Result / Not Relevant).
"""
import openai
from sheets_utils import sheet_to_df, df_to_sheet
from config import OPENAI_API_KEY
from prompts.gpt1_categorization_prompt import load_prompt
import time

openai.api_key = OPENAI_API_KEY

SYSTEM = ("You are a classifier: categorize short job-related notifications into "
          "one of: Admit Card, Job Notification, Result, Not Relevant. Be concise.")

def call_gpt_categorize(text: str, prompt_template:str):
    prompt = prompt_template.replace("<<TEXT>>", text)
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini", # placeholder; update to your available model
        messages=[
            {"role":"system", "content": SYSTEM},
            {"role":"user", "content": prompt}
        ],
        temperature=0
    )
    return resp['choices'][0]['message']['content'].strip()

def main():
    df = sheet_to_df()
    if df is None or df.empty:
        print("Sheet empty.")
        return
    # ensure columns
    if "category" not in df.columns:
        df["category"] = ""
    for idx, row in df.iterrows():
        if row.get("category") and str(row.get("category")).strip():
            continue
        title = row.get("title", "")
        prompt_template = load_prompt()
        try:
            cat = call_gpt_categorize(title, prompt_template)
        except Exception as e:
            print("GPT error:", e)
            cat = "Not Relevant"
        df.at[idx, "category"] = cat
        # small delay to avoid hitting rate limits
        time.sleep(1.0)
    df_to_sheet(df)
    print("Categorization completed and sheet updated.")

if __name__ == "__main__":
    main()
