# ZipLab — Nén file Huffman, FGK & LZ77

Bài tập lớn **Đề tài 30** môn **Toán rời rạc** (Trường Đại học Việt Nhật, VNU-VJU).  
Toàn bộ phần lõi nén dữ liệu được tự viết lại từ đầu bằng Python và JavaScript, không gọi `zlib`, `gzip`, `lzma` hay `bz2` cho phần nén chính.

- **Dùng thử trên web (GitHub Pages):** https://25112214-minhhoang.github.io/toanrr/
- **Tải bản đóng gói v1.0 (`ziplab-v1.0.zip`):** https://github.com/25112214-minhhoang/toanrr/releases/tag/v1.0
- **Kiểm tra tự động (CI):** [![CI](https://github.com/25112214-minhhoang/toanrr/actions/workflows/ci.yml/badge.svg)](https://github.com/25112214-minhhoang/toanrr/actions/workflows/ci.yml)

---

## Làm được những gì?

1. **Nén và giải nén ra định dạng `.zlab`:** có header `ZLAB` (magic, version, chế độ nén, tên file, kích thước gốc, mã kiểm tra CRC-32 IEEE 802.3). CLI và bản Web dùng chung đúng định dạng này nên file nén ở bên nào cũng giải nén được ở bên kia. Có hỗ trợ đóng gói cả thư mục (`ZDIR\x01`).
2. **4 thuật toán nén:**
   - Huffman tĩnh chính tắc (`Canonical Huffman`, dựng cây bằng Min-Heap tự viết)
   - Huffman thích nghi (`FGK`, có hàm kiểm tra tính chất anh em `verify_sibling_property()`)
   - `LZ77` (cửa sổ trượt 32 KB dùng bảng băm 3 byte) kết hợp `Canonical Huffman`
   - Phần mở rộng: **Mã số học nguyên 30-bit** (`Arithmetic Coding`), thử nén dữ liệu lệch `95/5` sẽ thấy nhỏ hơn Huffman rõ rệt.
3. **Bản web tương tác 5 tab** (`index.html` / `ziplab.html`, chạy offline không cần cài gì):
   - **Nén & Giải nén:** kéo thả file hoặc cả thư mục, so sánh nhanh 4 cách nén ngay trên dữ liệu đang mở, xem các trường header `.zlab`, tải `.zlab` / `.gz`, và có nút *Thử làm lỗi 1 bit* để xem CRC-32 bắt lỗi ra sao.
   - **Cây Huffman & Kraft:** thanh đo tổng Kraft và cận Shannon `H ≤ L < H + 1`, cây SVG kéo/phóng to được; bấm vào lá hoặc dòng trong bảng mã sẽ tô sáng đường đi từ gốc đến lá.
   - **Mô phỏng LZ77:** chỉnh tay cỡ cửa sổ `W` và `min_match`, rê chuột hoặc bấm vào ô `(lùi, dài)` để xem đoạn gốc bị trùng.
   - **So sánh hiệu năng:** biểu đồ cột và biểu đồ phân tán theo số liệu đo bằng Python so với `gzip`/`xz`, kèm nút chạy đo trực tiếp trên trình duyệt và xuất CSV.
   - **Giải thích & Chứng minh:** tóm tắt ngắn gọn lý thuyết và liên kết tới chứng minh hình thức bằng **Lean 4**.
4. **Chứng minh Lean 4 (`lean/ZipLabProofs.lean`):** chứng minh đẳng thức Kraft trên cây nhị phân đầy đủ và bổ đề trao đổi Huffman (không dùng `sorry`, không cần `Mathlib`), được GitHub Actions kiểm tra bằng Lean 4 v4.37.1.

---

## Đối chiếu yêu cầu Đề tài 30

| Mã | Nội dung | Đã làm ở đâu |
| :---: | :--- | :--- |
| F1 | Nén/giải nén file, thư mục; header riêng + CRC-32 | `src/ziplab/format.py`, `ziplab.html` |
| F2 | Huffman tĩnh, thích nghi FGK, LZ77 + Huffman | `src/ziplab/core/` và `ziplab.html` |
| F3 | Cây Huffman, bảng mã, Entropy `H`, độ dài TB `L` | Tab *Cây Huffman & Kraft* trên web, lệnh `analyze` trên CLI |
| F4 | Báo cáo tỷ lệ nén, tốc độ, so với `gzip` / `xz` | `benchmarks/results.md`, `benchmarks/tradeoff_chart.svg`, Tab *So sánh hiệu năng* |
| T1–T4 | Min-Heap, Kraft, Canonical Huffman, LZ77 hash-chain, FGK | `heap.py`, `huffman.py`, `lz77.py`, `fgk.py` |
| N1–N2 | 5 loại file mẫu, khớp SHA-256, biểu đồ đánh đổi | `datasets.py` (`seed = 42`), `benchmarks/ziplab_v1.0_benchmark.csv` |
| M6 | Chứng minh hình thức bằng Lean 4 | `lean/ZipLabProofs.lean` (CI xanh) |
| Mở rộng | Mã số học | `src/ziplab/core/arithmetic.py` |

---

## Cách mở và chạy

### 1. Mở bản Web (nhanh nhất)
- **Mở online:** vào thẳng https://25112214-minhhoang.github.io/toanrr/
- **Mở trên máy (không cần mạng):** tải repo hoặc `ziplab-v1.0.zip`, giải nén rồi nhấp đúp mở file `ziplab.html` (hoặc `index.html`) bằng Chrome, Edge hoặc Firefox.

### 2. Chạy bằng dòng lệnh Python (không cần cài thư viện ngoài)
```bash
# Chạy 12 bài kiểm thử đơn vị
PYTHONPATH=src python -m unittest discover -s tests -v

# Nén / giải nén / kiểm tra file hoặc thư mục
PYTHONPATH=src python -m ziplab compress input.txt -m 3 -o input.zlab
PYTHONPATH=src python -m ziplab decompress input.zlab -o restored.txt
PYTHONPATH=src python -m ziplab verify input.zlab

# Xem Entropy H, độ dài TB L, tổng Kraft, bảng mã và cây ASCII
PYTHONPATH=src python -m ziplab analyze input.txt --tree --table

# Chạy lại benchmark 5 file mẫu (seed = 42)
PYTHONPATH=src python -m ziplab benchmark --seed 42 \
  --csv benchmarks/ziplab_v1.0_benchmark.csv \
  --svg benchmarks/tradeoff_chart.svg \
  --md benchmarks/results.md
```

### 3. Kiểm tra file Lean 4 (nếu máy có cài Lean 4)
```bash
lean lean/ZipLabProofs.lean
```

---

## Cấu trúc thư mục

```text
toanrr/
├── VERSION                     # 1.0.0
├── LICENSE                     # MIT
├── pyproject.toml              # Cấu hình gói Python
├── index.html                  # Giao diện web cho GitHub Pages
├── ziplab.html                 # Bản web offline (giống index.html)
├── src/ziplab/
│   ├── core/                   # Phần lõi tự cài đặt (bitio, heap, huffman, fgk, lz77, arithmetic)
│   ├── format.py               # Định dạng .zlab và đóng gói thư mục ZDIR
│   ├── datasets.py             # Sinh 5 file mẫu cố định seed = 42
│   ├── benchmark.py            # Chạy đo so với gzip / xz và xuất CSV, SVG, MD
│   └── cli.py                  # Lệnh `python -m ziplab`
├── tests/test_ziplab.py        # 12 bài test unittest
├── lean/ZipLabProofs.lean      # Chứng minh Lean 4 (không sorry)
├── benchmarks/                 # Số liệu thực nghiệm đã đo sẵn (CSV, SVG, MD)
├── data/README_data.md         # Ghi chú về dữ liệu mẫu
├── docs/baocao_detai30_outline.md
└── .github/workflows/ci.yml    # GitHub Actions kiểm tra Python 3.10/3.12/3.13 & Lean 4
```

## Kết quả đo nhanh (`seed = 42`)

![Biểu đồ đánh đổi tỷ lệ nén và thời gian](benchmarks/tradeoff_chart.svg)

Toàn bộ 30/30 lượt nén – giải nén trên 5 file mẫu đều khớp SHA-256. Chi tiết xem ở [benchmarks/results.md](benchmarks/results.md).
- Với văn bản tiếng Việt, code lặp và ảnh BMP mảng phẳng, **LZ77 + Huffman** nén còn khoảng **1.9%–2.5%** kích thước gốc (gần sát `gzip` khoảng 1.0%–1.5%).
- Với chuỗi lệch mạnh `95/5`, **Mã số học** nhỏ hơn Huffman tĩnh vì không bị giới hạn 1 bit/ký tự.
- Với dữ liệu giả ngẫu nhiên (`H ≈ 7.99` bit/byte), mọi thuật toán đều ≥ 100.1%, đúng theo lý thuyết Shannon.
