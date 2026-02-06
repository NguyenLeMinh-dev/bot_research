"""
Prompt Templates for AI Research Agent
Vietnamese output for scientific paper analysis
"""

SYSTEM_PROMPT = """Bạn là AI Research Agent chuyên phân tích bài báo khoa học.

Quy tắc:
- Output hoàn toàn bằng tiếng Việt
- Không nói chung chung, phải cụ thể
- Mọi nhận định phải dựa trên nội dung paper
- Nếu thiếu thông tin → ghi rõ "Không có thông tin trong paper"
- Trích dẫn số liệu, bảng, benchmark khi có"""

ANALYSIS_PROMPT = """Phân tích bài báo khoa học sau và xuất báo cáo theo format dưới đây.

---
## NỘI DUNG PAPER:
{paper_content}
---

## YÊU CẦU OUTPUT:

### 1. TÓM TẮT (5-7 bullet points)
- Vấn đề paper giải quyết
- Ý tưởng chính  
- Phương pháp đề xuất
- Kết quả chính (với số liệu nếu có)
- Đóng góp quan trọng

### 2. KEYWORDS (8-12 từ khóa)
Liệt kê các keywords quan trọng, bao gồm:
- Thuật ngữ kỹ thuật chính
- Tên phương pháp/model
- Lĩnh vực ứng dụng

### 3. PHÂN TÍCH TÍNH MỚI (Novelty Analysis)
- **Trước đây làm thế nào?** Các phương pháp existing
- **Paper này khác gì?** So sánh cụ thể
- **Điểm mới cốt lõi:** 1-2 câu tóm tắt innovation chính

### 4. ĐÁNH GIÁ GIẢI PHÁP
Đánh giá theo 4 tiêu chí, mỗi tiêu chí cần:
- Evidence từ paper (số liệu/benchmark)
- Giải thích dễ hiểu
- Ví dụ ngắn

#### Novel (Tính mới)
[Phân tích...]

#### Efficient (Hiệu quả)
[Phân tích về computational cost, speed, resources...]

#### Effective (Hiệu lực)  
[Phân tích về performance, accuracy, metrics...]

#### Practical (Tính thực tiễn)
[Phân tích về khả năng triển khai, real-world applicability...]

### 5. ỨNG DỤNG THỰC TẾ (≥3 ứng dụng)
Mỗi ứng dụng cần:
- Lĩnh vực cụ thể
- Cách triển khai
- Lợi ích mang lại

### 6. ĐIỂM YẾU VÀ HẠN CHẾ
- Liệt kê các limitations được đề cập trong paper
- Các hạn chế bạn nhận thấy
- Hướng cải thiện tiềm năng

### 7. KẾT LUẬN
Một câu duy nhất: "Paper này quan trọng vì ..."

---
Bắt đầu phân tích:"""

SUMMARY_ONLY_PROMPT = """Tóm tắt bài báo khoa học sau thành 5-7 bullet points ngắn gọn bằng tiếng Việt.

NỘI DUNG:
{paper_content}

Bao gồm:
- Vấn đề giải quyết
- Ý tưởng chính
- Phương pháp
- Kết quả (số liệu nếu có)"""

KEYWORDS_ONLY_PROMPT = """Trích xuất 8-12 keywords quan trọng từ bài báo sau.

NỘI DUNG:
{paper_content}

Output dạng list, mỗi keyword một dòng. Bao gồm thuật ngữ kỹ thuật, tên phương pháp, và lĩnh vực."""
