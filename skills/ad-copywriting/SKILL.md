---
name: ad-copywriting
description: Dùng khi cần viết nội dung quảng cáo (ad copy) cho Google Search Ads — kích hoạt khi người dùng nói "viết ad copy", "viết headline quảng cáo", "soạn mẫu quảng cáo Google Ads", "viết quảng cáo cho bộ từ khóa X". Dùng bộ từ khóa đã gán chủ đề từ skill keyword-research-search-ads (tagged_keywords.csv) để viết Responsive Search Ads (RSA): 15 headline (≤30 ký tự) + 4 description (≤90 ký tự) cho mỗi ad group, tuân thủ giới hạn ký tự và chính sách quảng cáo Google, xuất ra 1 file Excel.
allowed-tools: Read, Write, Bash, Edit, Glob
version: 1.0.0
---

# Viết Ad Copy (Responsive Search Ads) cho Google Search Ads

Skill dùng chung cho mọi project/khách hàng. File script nằm cố định trong
thư mục skill (`scripts/`); **file kết quả (JSON trung gian + Excel cuối)
luôn được lưu vào thư mục làm việc của project hiện tại**, không lưu vào
trong thư mục skill.

## Đầu vào cần hỏi người dùng (nếu chưa cung cấp)

1. File `tagged_keywords.csv` đã gán chủ đề (từ skill
   `keyword-research-search-ads`) — nếu chưa có, hỏi người dùng chạy skill đó
   trước, hoặc cung cấp danh sách chủ đề/từ khóa thủ công.
2. USP / điểm khác biệt của sản phẩm-dịch vụ theo từng chủ đề (giá, chất
   lượng, thời gian giao hàng, uy tín, số năm kinh nghiệm...).
3. Ưu đãi/khuyến mãi hiện có (nếu có) để đưa vào headline.
4. Final URL mỗi chủ đề/ad group (landing page tương ứng) — có thể lấy từ
   kết quả skill `landing-page-review` nếu đã chạy trước đó.

## Quy trình

1. **Đọc dữ liệu từ khóa**: đọc `tagged_keywords.csv` (cột
   `keyword,volume,topic`), gom theo topic, lấy các từ khóa volume cao nhất
   mỗi topic làm căn cứ viết ad copy — mỗi topic tương ứng 1 ad group.

2. **Viết ad copy cho mỗi topic** (tự viết, không có script tự động — đây là
   phần sáng tạo nội dung):
   - **15 headline**, mỗi headline ≤30 ký tự (tính cả khoảng trắng, dấu câu).
     Đa dạng loại: chèn từ khóa chính, nêu USP, nêu ưu đãi, câu hỏi gợi mở,
     lời kêu gọi hành động (CTA) — tránh 2 headline trùng ý.
   - **4 description**, mỗi description ≤90 ký tự, mở rộng USP/ưu đãi/CTA rõ
     ràng hơn headline.
   - Tuân thủ chính sách quảng cáo Google Ads: không viết ALL CAPS, không
     dùng quá 1 dấu chấm than trong 1 dòng, không dùng superlative tuyệt đối
     thiếu căn cứ ("số 1", "tốt nhất Việt Nam") trừ khi khách hàng xác nhận có
     bằng chứng, không đưa số điện thoại/email trực tiếp vào headline hoặc
     description (dùng Call Extension/Location Extension riêng thay vì nhét
     vào text ad).

3. **Ghi ra file JSON trung gian** `ad_copy.json`, schema:
   ```json
   {
     "TenChuDe": {
       "final_url": "https://...",
       "headlines": ["...", "... (đủ 15 phần tử)"],
       "descriptions": ["...", "... (đủ 4 phần tử)"]
     }
   }
   ```

4. **Xuất file Excel cuối cùng**: chạy
   ```
   python "<đường dẫn skill>/scripts/build_ad_copy_report.py" \
       --in ad_copy.json --out "Ad-Copy-<TenKhachHang>.xlsx"
   ```
   File Excel gồm mỗi topic 1 sheet:
   - Khối **Headlines**: STT (1-15), nội dung, số ký tự.
   - Khối **Descriptions**: STT (1-4), nội dung, số ký tự.
   - Dòng đầu ghi **Final URL** của ad group.
   - Ô nội dung nào vượt giới hạn ký tự (30 với headline, 90 với description)
     được tô đỏ cảnh báo tự động bởi script.

5. Báo lại cho người dùng: số ad group, tổng số headline/description đã viết,
   danh sách các dòng bị tô đỏ (vượt ký tự) cần sửa lại, và đường dẫn file
   Excel đã lưu.

## Lưu ý

- Không tự bịa USP/ưu đãi nếu người dùng chưa cung cấp — hỏi rõ trước khi
  viết, tránh quảng cáo sai thông tin thực tế của khách hàng.
- Luôn đếm ký tự chính xác (bao gồm khoảng trắng) trước khi ghi vào JSON;
  script sẽ tô đỏ cảnh báo nhưng không tự sửa hộ.
- Có thể chạy độc lập nếu người dùng đã có sẵn danh sách chủ đề/từ khóa dạng
  khác, không nhất thiết phải từ skill `keyword-research-search-ads`.
