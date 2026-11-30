import os
import subprocess
import requests
from openai import OpenAI

# 1. Cấu hình đường dẫn GitHub Raw để tải prompt
PROMPT_CODE_REVIEW_URL = "https://raw.githubusercontent.com/CHÈN_USERNAME_GITHUB_CỦA_BẠN/my-ai-skills/main/code-review-gpt.md"

# 2. Khởi tạo kết nối tới LM Studio Local Server (Port 1234)
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

def fetch_prompt(url):
    """Tải prompt mới nhất từ GitHub Repo"""
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text
        else:
            print(f"⚠️ Không tải được prompt từ GitHub (Mã lỗi: {response.status_code}). Sử dụng prompt mặc định.")
            return "Bạn là QA Auditor. Hãy tìm lỗi logic trong git diff sau."
    except Exception as e:
        print(f"⚠️ Lỗi kết nối GitHub: {e}")
        return "Bạn là QA Auditor. Hãy tìm lỗi logic trong git diff sau."

def run_pipeline():
    print("🚀 [Bước 1] Lấy git diff mới nhất từ thay đổi của Claude...")
    try:
        git_diff = subprocess.check_output(["git", "diff", "HEAD~1"]).decode("utf-8")
    except Exception as e:
        print("❌ Lỗi khi lấy git diff. Đảm bảo đây là một Git Repository và đã có commit.")
        return

    if not git_diff.strip():
        print("⚠️ Không tìm thấy thay đổi nào trong code (git diff rỗng)!")
        return

    print("📥 [Bước 2] Tải quy tắc Code Review từ GitHub Repo...")
    system_prompt = fetch_prompt(PROMPT_CODE_REVIEW_URL)

    print("🔍 [Bước 3] Đang gửi code sang Qwen2.5-Coder trên LM Studio để soi lỗi...")
    try:
        review_response = client.chat.completions.create(
            model="local-model", # LM Studio tự dùng model đang load (Qwen2.5-Coder-14B)
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Hãy rà soát đoạn git diff sau đây:\n\n{git_diff}"}
            ],
            temperature=0.2
        )
        code_bugs = review_response.choices[0].message.content
    except Exception as e:
        print(f"❌ Không thể kết nối LM Studio. Bạn đã Start Server tại localhost:1234 chưa? Lỗi: {e}")
        return

    print("📝 [Bước 4] Đóng gói báo cáo nghiệm thu...")
    report_content = f"""# BÁO CÁO NGHIỆM THU KIỂM THỬ TỰ ĐỘNG

## 1. Kết quả rà soát Code (Qwen2.5-Coder / LM Studio):
{code_bugs}

---
*Báo cáo được khởi tạo tự động bởi hệ thống Multi-AI Orchestrator.*
"""
    
    os.makedirs("reports", exist_ok=True)
    report_path = os.path.join("reports", "REPORT_LATEST.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    print(f"✅ Đã hoàn tất! Báo cáo được lưu tại: `{report_path}`.")
    print("👉 Bây giờ bạn chỉ cần mở file báo cáo và ném danh sách bug lại cho Claude sửa!")

if __name__ == "__main__":
    run_pipeline()
