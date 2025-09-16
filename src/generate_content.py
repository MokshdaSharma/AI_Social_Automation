"""
For each row with a category and non-processed, call GPT-2 prompt to generate:
- Instagram post (caption + hashtags)
- Blog article draft (with links)
- YouTube reel caption and hashtags
- Thumbnail suggestion (text + composition)
Then update the sheet.
"""
import openai
from sheets_utils import sheet_to_df, df_to_sheet
from config import OPENAI_API_KEY
import time
from pathlib import Path

openai.api_key = OPENAI_API_KEY
PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "gpt2_content_generation_prompt.txt"

def load_prompt():
    return PROMPT_PATH.read_text()

def call_gpt_generate(entry: dict, prompt_template: str):
    # replace placeholder with structured JSON-like instruction
    prompt = prompt_template.replace("<<TITLE>>", entry.get("title",""))
    prompt = prompt.replace("<<CATEGORY>>", entry.get("category",""))
    prompt = prompt.replace("<<SOURCE>>", entry.get("source",""))
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role":"system","content":"You are a content creator for short social posts and blog drafts."},
                  {"role":"user","content":prompt}],
        temperature=0.7
    )
    return resp['choices'][0]['message']['content'].strip()

def main():
    df = sheet_to_df()
    if df is None or df.empty:
        print("sheet empty")
        return
    if "processed" not in df.columns:
        df["processed"] = "no"
    prompt_template = load_prompt()
    for idx, row in df.iterrows():
        if str(row.get("processed","")).lower() == "yes":
            continue
        if str(row.get("category","")).strip().lower() == "not relevant":
            df.at[idx, "not_relevant"] = "yes"
            df.at[idx, "processed"] = "yes"
            continue
        entry = row.to_dict()
        try:
            out = call_gpt_generate(entry, prompt_template)
        except Exception as e:
            print("GPT error:", e)
            continue
        # The GPT-2 prompt should request a JSON output; parse minimally
        # Here we'll assume GPT returns a JSON-like block. Simple parse:
        import json, re
        m = re.search(r"\{.*\}", out, re.DOTALL)
        if m:
            try:
                payload = json.loads(m.group(0))
            except:
                payload = {"instagram_post": out}
        else:
            payload = {"instagram_post": out}

        # Update df with fields if present
        for k in ["instagram_post","blog_article","youtube_reel","youtube_thumbnail","blog_link"]:
            if k in payload:
                df.at[idx, k] = payload[k]
        df.at[idx, "processed"] = "yes"
        time.sleep(1.0)
    df_to_sheet(df)
    print("Content generation finished and sheet updated.")

if __name__ == "__main__":
    main()
