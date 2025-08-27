# Payslip System

Hệ thống sinh phiếu lương tự động với **FastAPI + n8n + PostgreSQL** (Docker Compose).

## Chức năng
- FastAPI: render template DOCX → PDF
- n8n: workflow tự động nhận dữ liệu → gọi API FastAPI → gửi mail
- PostgreSQL: lưu trữ dữ liệu n8n

## Yêu cầu
- Docker Desktop (≥ 8GB RAM)
- Git

## Cài đặt
Clone repo:
```bash
git clone https://github.com/<username>/payslip-system.git
cd payslip-system
```
Tạo file .env từ mẫu:
```bash
cp .env.example .env
```

Chạy:
```bash
docker compose up -d --build
```