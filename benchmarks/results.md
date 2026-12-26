# Kết quả thực nghiệm ZipLab v1.0 (seed=42)

| Tệp (Gốc) | Thuật toán | Nén (B) | Tỷ lệ | Tốc độ (MB/s) | Thời gian (ms) | H / L (bit) | SHA-256 |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| `1_vanban_VN.txt` (23.0 KB) | Huffman tĩnh (Canonical) | 14,898 | 63.2% | 0.12 | 192.22 | 4.97 / 5.0038 | OK |
| `1_vanban_VN.txt` (23.0 KB) | Huffman thích nghi (FGK) | 15,045 | 63.8% | 0.02 | 1257.35 | 4.97 / — | OK |
| `1_vanban_VN.txt` (23.0 KB) | LZ77 + Huffman | 601 | 2.5% | 0.39 | 57.26 | 4.97 / — | OK |
| `1_vanban_VN.txt` (23.0 KB) | Mã số học 30-bit (Mở rộng) | 14,863 | 63.0% | 0.08 | 265.36 | 4.97 / — | OK |
| `1_vanban_VN.txt` (23.0 KB) | gzip (đối chứng) | 360 | 1.5% | 7.36 | 3.05 | 4.97 / — | OK |
| `1_vanban_VN.txt` (23.0 KB) | xz/lzma (đối chứng) | 332 | 1.4% | 1.66 | 13.56 | 4.97 / — | OK |
| `2_manguon.js` (17.0 KB) | Huffman tĩnh (Canonical) | 10,412 | 60.0% | 0.17 | 98.23 | 4.70 / 4.7500 | OK |
| `2_manguon.js` (17.0 KB) | Huffman thích nghi (FGK) | 10,517 | 60.6% | 0.02 | 690.00 | 4.70 / — | OK |
| `2_manguon.js` (17.0 KB) | LZ77 + Huffman | 382 | 2.2% | 0.23 | 71.75 | 4.70 / — | OK |
| `2_manguon.js` (17.0 KB) | Mã số học 30-bit (Mở rộng) | 10,349 | 59.6% | 0.09 | 193.49 | 4.70 / — | OK |
| `2_manguon.js` (17.0 KB) | gzip (đối chứng) | 209 | 1.2% | 72.33 | 0.23 | 4.70 / — | OK |
| `2_manguon.js` (17.0 KB) | xz/lzma (đối chứng) | 232 | 1.3% | 1.43 | 11.60 | 4.70 / — | OK |
| `3_dulieu.csv` (12.1 KB) | Huffman tĩnh (Canonical) | 7,366 | 59.3% | 0.14 | 85.70 | 4.64 / 4.6728 | OK |
| `3_dulieu.csv` (12.1 KB) | Huffman thích nghi (FGK) | 7,332 | 59.0% | 0.03 | 419.07 | 4.64 / — | OK |
| `3_dulieu.csv` (12.1 KB) | LZ77 + Huffman | 3,229 | 26.0% | 0.07 | 181.71 | 4.64 / — | OK |
| `3_dulieu.csv` (12.1 KB) | Mã số học 30-bit (Mở rộng) | 7,351 | 59.2% | 0.08 | 154.85 | 4.64 / — | OK |
| `3_dulieu.csv` (12.1 KB) | gzip (đối chứng) | 2,416 | 19.4% | 12.00 | 0.99 | 4.64 / — | OK |
| `3_dulieu.csv` (12.1 KB) | xz/lzma (đối chứng) | 1,792 | 14.4% | 0.66 | 17.90 | 4.64 / — | OK |
| `4_anh_mau.bmp` (18.8 KB) | Huffman tĩnh (Canonical) | 7,603 | 39.5% | 0.21 | 86.94 | 3.00 / 3.1325 | OK |
| `4_anh_mau.bmp` (18.8 KB) | Huffman thích nghi (FGK) | 7,592 | 39.4% | 0.05 | 357.73 | 3.00 / — | OK |
| `4_anh_mau.bmp` (18.8 KB) | LZ77 + Huffman | 361 | 1.9% | 0.20 | 90.32 | 3.00 / — | OK |
| `4_anh_mau.bmp` (18.8 KB) | Mã số học 30-bit (Mở rộng) | 7,310 | 38.0% | 0.10 | 180.67 | 3.00 / — | OK |
| `4_anh_mau.bmp` (18.8 KB) | gzip (đối chứng) | 193 | 1.0% | 43.87 | 0.42 | 3.00 / — | OK |
| `4_anh_mau.bmp` (18.8 KB) | xz/lzma (đối chứng) | 208 | 1.1% | 1.83 | 10.01 | 3.00 / — | OK |
| `5_danen_random.bin` (16.0 KB) | Huffman tĩnh (Canonical) | 16,932 | 103.3% | 0.07 | 217.14 | 7.99 / 7.9996 | OK |
| `5_danen_random.bin` (16.0 KB) | Huffman thích nghi (FGK) | 16,762 | 102.3% | 0.00 | 4747.81 | 7.99 / — | OK |
| `5_danen_random.bin` (16.0 KB) | LZ77 + Huffman | 17,196 | 105.0% | 0.05 | 296.16 | 7.99 / — | OK |
| `5_danen_random.bin` (16.0 KB) | Mã số học 30-bit (Mở rộng) | 17,162 | 104.7% | 0.04 | 348.01 | 7.99 / — | OK |
| `5_danen_random.bin` (16.0 KB) | gzip (đối chứng) | 16,407 | 100.1% | 13.59 | 1.15 | 7.99 / — | OK |
| `5_danen_random.bin` (16.0 KB) | xz/lzma (đối chứng) | 16,444 | 100.4% | 0.96 | 16.26 | 7.99 / — | OK |
