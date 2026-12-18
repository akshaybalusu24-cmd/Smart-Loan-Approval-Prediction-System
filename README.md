# SMART LOAN AI – India

Multi-bank loan discovery and educational comparison platform for Indian financial institutions.

## Setup on Windows

```powershell
cd "C:\Users\sohin\OneDrive\Desktop\AKSHAY \project\smart-loan-india"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>

## Default admin

- Email: `admin@smartloan.ai`
- Password: `Admin@12345`

## Important

The database contains bank names and product categories, but no invented current interest rates. Products with unavailable rates display `Rate verification required`. Only information entered and source-linked by an administrator should be treated as verified.
