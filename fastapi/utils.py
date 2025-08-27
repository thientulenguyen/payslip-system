import pandas as pd
import math

# --- Định dạng số làm tròn và float ---
# def format_number_roundup_float(val):
#     """Làm tròn lên và hiển thị số dạng float .0"""
#     try:
#         val = float(val)
#         val = math.ceil(val)
#         return f"{val:.1f}"
#     except:
#         return str(val)
def format_number_roundup_float(val):
    """
    Làm tròn lên và hiển thị dưới dạng float có .0 (ví dụ: 4.0).
    Nếu không hợp lệ thì trả về "0.0".
    """
    try:
        val = float(val)
        val = math.ceil(val)
        return f"{val:.1f}"
    except (ValueError, TypeError):
        return "0.0"

def format_number_float_with_parentheses(val):
    """
    Giữ nguyên dạng float. Nếu số âm, hiển thị trong ngoặc (ví dụ: (2.5)).
    Nếu không hợp lệ, trả về chuỗi ban đầu.
    """
    try:
        val = float(val)
        if val < 0:
            return f"({abs(val):.1f})"
        return f"{val:.1f}"
    except (ValueError, TypeError):
        return str(val)


def format_number_int_with_parentheses(val):
    """Làm tròn lên số âm hiển thị trong ngoặc"""
    try:
        val = float(val)
        val = math.ceil(val)
        if val < 0:
            return f"({abs(int(val))})"
        return str(int(val))
    except:
        return str(val)

def clean_bank_number(val):
    try:
        if isinstance(val, float) or isinstance(val, int):
            return str(int(val)).zfill(13)
        if isinstance(val, str):
            return val.strip()
    except:
        return ""
    return str(val)

def safe_get_sum(*args):
    return sum([float(v) if pd.notna(v) else 0 for v in args])

def format_gender(val):
    if isinstance(val, str):
        val = val.strip().lower()
        if val in ["nam", "male"]:
            return "Anh"
        elif val in ["nữ", "nu", "female"]:
            return "Chị"
    return ""

def format_integer(val):
    try:
        if pd.isna(val):
            return "0"
        return str(int(val)) if float(val).is_integer() else str(val)
    except (ValueError, TypeError):
        return str(val)

def format_currency(val):
    try:
        return "{:,.0f}".format(float(val))
    except (ValueError, TypeError):
        return val

def format_date(val):
    try:
        dt = pd.to_datetime(val)
        return dt.strftime("%d/%b/%Y")
    except (ValueError, TypeError):
        return val

def format_number(val):
    if pd.isna(val):
        return 0
    if isinstance(val, float) and val.is_integer():
        return f"{int(val):,}"
    if isinstance(val, (int, float)):
        return f"{val:,.0f}"
    if isinstance(val, pd.Timestamp):
        return val.strftime("%d/%b/%Y")
    return str(val)

def is_blank(value):
    if value is None:
        return True
    if isinstance(value, float) and str(value).lower() == "nan":
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False

# --- Đọc và làm sạch cột của file Excel ---
def read_clean_excel_row45(file_path: str, sheet_name: str, header_rows=[3, 4]) -> pd.DataFrame:
    """Đọc Excel với header ở dòng 4-5 (chỉ số 3-4), làm sạch cột"""
    def clean_column(col):
        a, b = col
        a = str(a).replace("\n", " ").strip() if pd.notna(a) else ""
        b = str(b).replace("\n", " ").strip() if pd.notna(b) else ""
        if not a and not b:
            return None
        if not b or b.lower().startswith("unnamed"):
            return a
        if not a or a.lower().startswith("unnamed"):
            return b
        return f"{a} - {b}"

    df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_rows)
    df.columns = [clean_column(col) for col in df.columns]
    df = df.loc[:, df.columns.notnull()]
    return df

def read_clean_excel_row34(file_path: str, sheet_name: str, header_rows=[2, 3]) -> pd.DataFrame:
    """Đọc Excel với header ở dòng 3-4 (chỉ số 2-3), làm sạch cột"""
    def clean_column(col):
        a, b = col
        a = str(a).replace("\n", " ").strip() if pd.notna(a) else ""
        b = str(b).replace("\n", " ").strip() if pd.notna(b) else ""
        if not a and not b:
            return None
        if not b or b.lower().startswith("unnamed"):
            return a
        if not a or a.lower().startswith("unnamed"):
            return b
        return f"{a} - {b}"

    df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_rows)
    df.columns = [clean_column(col) for col in df.columns]
    df = df.loc[:, df.columns.notnull()]
    return df
