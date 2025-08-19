# Chatbot Customer Support — Toko Online

Sistem chatbot customer support untuk toko online sederhana. Bot menjawab pertanyaan dasar pelanggan menggunakan **LLM lokal (Ollama)** dan **tool calling**, serta menyimpan seluruh percakapan ke **SQLite**.

---

## 1) Instalasi & Requirement (Local)

**Prasyarat**
- **Python 3.10+** (disarankan)
- **Ollama** terpasang & model **`llama3.2:3b`** sudah di-pull
- Windows/macOS/Linux (SQLite sudah tersedia di Python)

**Langkah**
1. Buat virtualenv & install dependency:
   ```bash
   python -m venv .venv
   # Windows
   .\.venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate

   pip install -r requirement.txt
   ```

2. Jalankan Ollama & siapkan model:
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   # opsional tes cepat
   ollama run llama3.2:3b
   ```
   Aplikasi memanggil Ollama pada `http://localhost:11434` (bisa diganti via env `OLLAMA_URL`).

3. Inisialisasi database (SQLite):
   ```bash
   python backend/db_init.py
   ```
   Script ini membuat `backend/db.sqlite` serta menerapkan skema + seed data.

4. Jalankan API:
   ```bash
   uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
   ```
   Endpoint yang tersedia:
   - `GET /health` — cek kesehatan
   - `POST /chat` — kirim pesan chat
   - `GET /sessions/{session_id}/history` — lihat riwayat sesi

**Tes cepat (PowerShell)**
```powershell
Invoke-RestMethod -Method GET -Uri http://127.0.0.1:8000/health

Invoke-RestMethod -Method POST -Uri http://127.0.0.1:8000/chat `
  -ContentType "application/json" `
  -Body '{"session_id":"s1","user_text":"Tell me about Acme Smartwatch X"}'
```

> **Troubleshooting singkat**: Jika `/chat` gagal dengan error koneksi ke Ollama, jalankan `ollama serve` (atau `ollama run llama3.2:3b`) hingga servis aktif.

---

## 2) Desain Database

Menggunakan **SQLite** dengan tabel:
- **conversations** — log setiap turn (user/assistant/tool) + metadata JSON  
  Kolom: `id, session_id, role, content, meta_json, created_at`
- **products** — katalog minimal untuk Q&A produk  
  Kolom: `id, name (UNIQUE), features`
- **policies** — kebijakan seperti garansi/retur  
  Kolom: `key (PRIMARY KEY), content`
- **orders** — data pesanan tiruan untuk demo status pesanan  
  Kolom: `order_id (PRIMARY KEY), status, eta`

Seed data contoh disediakan di `backend/seed_data.sql`. Skema ada di `backend/models.sql`.

---

## 3) Library & Framework

- **FastAPI** — REST API
- **Uvicorn** — ASGI server
- **httpx** — HTTP client ke Ollama
- **Pydantic** — model & validasi
- **python-dotenv** — opsional untuk env
> Daftar lengkap ada di `requirement.txt`.

---

## 4) Model LLM

- **Ollama** model **`llama3.2:3b`** (local)  
- **Arsitektur prompt 2-langkah**:
  1) **Planner** — memutuskan perlu tool call atau tidak; mengembalikan JSON `{ "action", "args" }`
  2) **Finalizer** — menyusun jawaban akhir; jika ada `tool_ctx`, diringkas ke bahasa alami  
Implementasi ada di `backend/llm_client.py` (mendukung `OLLAMA_URL`).

---

## 5) Tipe Pertanyaan yang Didukung

Minimal **3 tipe** (dapat diperluas):

1. **Informasi Produk**  
   Contoh: “Tell me about **Acme Smartwatch X**”, “Fitur **Acme Wireless Earbuds** apa?”  
   *Sumber data*: tabel `products`

2. **Kebijakan Garansi/Retur**  
   Contoh: “Apa **garansi** produk ini?”, “Bagaimana **retur**?”  
   *Sumber data*: tabel `policies` (`key = "warranty"` / `"returns"`)

3. **Status Pesanan**  
   Contoh: “Cek **order status** untuk `ORD-1001`”, “Tracking **ORD-1002** kapan ETA?”  
   *Sumber data*: tabel `orders`

> Memori singkat: bot memuat **3 turn terakhir** pada tiap sesi sebagai konteks. Semua turn (user/assistant/tool) dicatat ke `conversations`.

---

## 6) Tool Call

Dipicu otomatis oleh **Planner** berdasarkan intent pengguna; wiring terdapat di `backend/app.py`, fungsi berada di `backend/db.py`.

- **`lookup_order(order_id)`**  
  *Input*: `order_id` (string)  
  *Output*: `{found, order_id, status, eta}` / “Order not found”  
  *Sumber*: tabel `orders`

- **`get_product_info(name)`**  
  *Input*: `name` (string; LIKE)  
  *Output*: `{found, name, features}` / “Product not found”  
  *Sumber*: tabel `products`

- **`get_policy(key)`** (garansi/retur)  
  *Input*: `key` (`"warranty"` / `"returns"`)  
  *Output*: `{found, key, content}` / “Policy not found”  
  *Sumber*: tabel `policies`

> Hasil tool disimpan sebagai turn `role="tool"` (dengan metadata) sebelum dipakai dalam jawaban final.

---

## 7) API Ringkas

### `POST /chat`
**Body**
```json
{
  "session_id": "user123",
  "user_text": "Cek status order saya, ID ORD-1001"
}
```
**Response**
```json
{ "reply": "Pesanan ORD-1001 sudah dikirim dan diperkirakan tiba pada 20 Agustus 2025." }
```

### `GET /sessions/{session_id}/history`
Mengambil riwayat percakapan satu sesi.

### `GET /health`
Health check.

---

## 8) Ekspor Dump SQL (opsional untuk submission)

```bash
python backend/export_dump.py
```
Menghasilkan `backend/dump.sql` (skema + data). Tambahkan script ini bila belum ada.

