from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, Response
from docxtpl import DocxTemplate
from fillAutoWord_v2 import extract_payslip_variables_from_stream
import tempfile
import subprocess
import os
import json
import time
from pathlib import Path
from urllib.parse import quote
import unicodedata

app = FastAPI()

# --- Helper: convert DOCX -> PDF bằng LibreOffice, xuất ra thư mục out_dir ---
def convert_docx_to_pdf_with_libreoffice(docx_path: str, out_dir: str) -> str:
    subprocess.run([
        "soffice",
        "--headless",
        "--convert-to", "pdf",
        "--outdir", out_dir,
        docx_path
    ], check=True)
    pdf_name = Path(docx_path).with_suffix(".pdf").name
    return str(Path(out_dir) / pdf_name)

@app.get("/health")
def health():
    return {"status": "ok"}

# Nhận Excel, lưu tạm ra file rồi gọi hàm extract (hàm này cần file_path)
@app.post("/generate-html-data")
async def generate_html_data(excel: UploadFile = File(...)):
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            xlsx_path = os.path.join(tmpdir, f"upload_{int(time.time())}.xlsx")
            contents = await excel.read()
            with open(xlsx_path, "wb") as f:
                f.write(contents)

            result_data = extract_payslip_variables_from_stream(xlsx_path)

        return JSONResponse(content={"status": "success", "data": result_data}, status_code=200)

    except ValueError as ve:
        return JSONResponse(status_code=400, content={"status": "error", "message": str(ve)})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": f"Lỗi hệ thống: {str(e)}"})

# Nhận template DOCX + data JSON → render DOCX → convert PDF → trả file PDF từ bộ nhớ (không để lại file rác)
@app.post("/generate-payslip-pdf")
async def generate_payslip_pdf(
    template: UploadFile = File(...),
    data: str = Form(...)
):
    try:
        context = json.loads(data)
        msnv = context.get("msnv")
        if not msnv:
            return JSONResponse(status_code=400, content={"error": "Missing msnv"})

        with tempfile.TemporaryDirectory() as tmpdir:
            # ghi template vào file tạm
            template_path = os.path.join(tmpdir, f"{msnv}_template.docx")
            with open(template_path, "wb") as f:
                f.write(await template.read())

            # render DOCX
            rendered_docx = os.path.join(tmpdir, f"{msnv}.docx")
            doc = DocxTemplate(template_path)
            doc.render(context)
            doc.save(rendered_docx)

            # convert sang PDF
            pdf_path = convert_docx_to_pdf_with_libreoffice(rendered_docx, tmpdir)

            # đọc PDF vào bộ nhớ → trả về, sau đó tmpdir tự xóa
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()

        # ===== Header tải về: hỗ trợ UTF-8 (RFC 5987) + fallback ASCII để tránh lỗi latin-1 =====
        thoi_gian = context.get("thoi_gian", "")
        gioi_tinh = context.get("gioi_tinh", "")
        filename_utf8 = f"THLONE_Phiếu lương Tháng {thoi_gian}_{gioi_tinh} {msnv}.pdf"
        # Fallback ASCII không dấu
        ascii_fallback = unicodedata.normalize("NFKD", filename_utf8).encode("ascii", "ignore").decode("ascii") or "payslip.pdf"
        # filename* dùng UTF-8 + percent-encode
        disposition = f"attachment; filename=\"{ascii_fallback}\"; filename*=UTF-8''{quote(filename_utf8)}"

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": disposition}
        )

    except subprocess.CalledProcessError as ce:
        return JSONResponse(status_code=500, content={"error": f"LibreOffice convert failed: {str(ce)}"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
