import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from config import GOOGLE_SERVICE_ACCOUNT_FILE, GOOGLE_SHEET_ID

SCOPES = ["https://www.googleapis.com/auth/spreadsheets",
          "https://www.googleapis.com/auth/drive"]

def get_sheet():
    creds = Credentials.from_service_account_file(GOOGLE_SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    sh = client.open_by_key(GOOGLE_SHEET_ID)
    # Use sheet named 'data' or first worksheet
    try:
        ws = sh.worksheet("data")
    except Exception:
        ws = sh.get_worksheet(0)
    return sh, ws

def sheet_to_df():
    sh, ws = get_sheet()
    records = ws.get_all_records()
    df = pd.DataFrame(records)
    return df

def df_to_sheet(df: pd.DataFrame):
    sh, ws = get_sheet()
    ws.clear()
    ws.update([df.columns.values.tolist()] + df.fillna("").values.tolist())
