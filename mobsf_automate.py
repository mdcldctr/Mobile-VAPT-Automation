import os
import sys
import requests

# --- Configuration ---
MOBSF_URL = "http://localhost:8000"
API_KEY = "my_secure_mobsf_api_key_123"
HEADERS = {"Authorization": API_KEY}


def run_vapt_pipeline(apk_path):
    if not os.path.exists(apk_path):
        print(f"❌ Error: Cannot find APK file at '{apk_path}'")
        return

    app_name = os.path.splitext(os.path.basename(apk_path))[0]
    print(f"\n🚀 Starting automated VAPT for: {app_name}")

    # 1. Upload APK to MobSF
    print("📤 Uploading APK to MobSF container...")
    upload_url = f"{MOBSF_URL}/api/v1/upload"
    with open(apk_path, "rb") as f:
        files = {"file": (os.path.basename(apk_path), f, "application/octet-stream")}
        response = requests.post(upload_url, files=files, headers=HEADERS)

    if response.status_code != 200:
        print(f"❌ Upload failed: {response.text}")
        return

    upload_data = response.json()
    file_hash = upload_data["hash"]
    file_name = upload_data["file_name"]
    scan_type = upload_data["scan_type"]
    print(f"✅ Uploaded! File Hash: {file_hash}")

    # 2. Trigger Static Scan
    print("🔍 Running Static Code Analysis (Manifest, Decompilation & Security Scoring)...")
    scan_url = f"{MOBSF_URL}/api/v1/scan"
    scan_payload = {"scan_type": scan_type, "file_name": file_name, "hash": file_hash}
    scan_response = requests.post(scan_url, data=scan_payload, headers=HEADERS)

    if scan_response.status_code == 200:
        print("✅ Static Analysis Complete!")
    else:
        print(f"❌ Scan failed: {scan_response.text}")
        return

    # 3. Download the PDF Report
    print("📄 Generating and downloading PDF report...")
    pdf_url = f"{MOBSF_URL}/api/v1/download_pdf"
    pdf_response = requests.post(pdf_url, data={"hash": file_hash}, headers=HEADERS)

    if pdf_response.status_code == 200:
        report_filename = f"{app_name}_VAPT_Report.pdf"
        with open(report_filename, "wb") as pdf_file:
            pdf_file.write(pdf_response.content)
        print(f"🎉 SUCCESS! Report saved as: {report_filename}")
        print("\n💡 You can now open MobSF Web UI to start Dynamic Runtime tests!")
    else:
        print("❌ Failed to download PDF report.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python mobsf_automate.py <path_to_your_apk>")
    else:
        run_vapt_pipeline(sys.argv[1])
