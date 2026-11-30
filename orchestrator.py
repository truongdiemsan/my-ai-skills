import os
import subprocess
import requests
from openai import OpenAI

PROMPT_CODE_REVIEW_URL = "https://raw.githubusercontent.com/truongdiemsan/my-ai-skills/main/code-review-gpt.md"
MAX_DIFF_CHARS = 12000

client = OpenAI(base_url="http://127.0.0.1:1234/v1", api_key="lm-studio")

def fetch_prompt(url):
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            return r.text
    except Exception:
        pass
    return "Bạn là QA Auditor khó tính. Chỉ liệt kê lỗi logic, edge case và thiếu validate trong git diff. Không khen ngợi."

def get_loaded_model():
    try:
        models = client.models.list()
        if models.data:
            return models.data[0].id
    except Exception:
        pass
    return "qwen2.5-coder-14b-instruct"

def run_pipeline():
    print("[Buoc 1] Lay git diff moi nhat...")
    git_diff = subprocess.check_output(["git", "diff", "HEAD~1"], stderr=subprocess.STDOUT).decode("utf-8", errors="replace")
    if not git_diff.strip():
        print("Khong co thay doi nao trong git diff.")
        return
    if len(git_diff) > MAX_DIFF_CHARS:
        print(f"Diff dai ({len(git_diff)} ky tu), cat con {MAX_DIFF_CHARS} ky tu dau.")
        git_diff = git_diff[:MAX_DIFF_CHARS] + "\n\n... [DA CAT BOT] ..."

    print("[Buoc 2] Tai prompt code review...")
    system_prompt = fetch_prompt(PROMPT_CODE_REVIEW_URL)

    model_name = get_loaded_model()
    print(f"[Buoc 3] Gui code sang {model_name}...")
    try:
        res = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Hay ra soat doan git diff sau:\n\n{git_diff}"},
            ],
            temperature=0.2,
        )
        code_bugs = res.choices[0].message.content
    except Exception as e:
        print(f"Loi khi goi LM Studio: {e}")
        return

    print("[Buoc 4] Xuat bao cao...")
    os.makedirs("reports", exist_ok=True)
    out_path = os.path.join("reports", "REPORT_LATEST.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# BAO CAO NGHIEM THU\n\n## Model: {model_name}\n\n{code_bugs}\n")
    print(f"Hoan tat! Da luu tai {out_path}")

if __name__ == "__main__":
    run_pipeline()
