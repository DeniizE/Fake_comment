from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import time
import re
import sys
import os

# -------------------------------
# AYARLAR
# -------------------------------
URL = "https://www.trendyol.com/one-step/sac-sekillendirici-ve-sac-duzlestirici-fon-taragi-p-83828129/yorumlar?boutiqueId=61&merchantId=315582"

STEP = 5              # Sistematik adım
MAX_LEN = 150         # Maksimum yorum uzunluğu
MAX_SCROLL = 50       # Güvenlik limiti
WAIT_SCROLL = 2       # Scroll sonrası bekleme
MAX_SAMPLE = 100      # Üst sınır
TEST_SIZE = 20        # Test veri sayısı

# -------------------------------
# DRIVER
# -------------------------------
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get(URL)
time.sleep(3)

# -------------------------------
# TOPLAM YORUM SAYISI
# -------------------------------
xpath = "/html/body/div[1]/div/div[3]/div[1]/div[1]/div[4]/strong[2]"

try:
    raw_text = driver.find_element(By.XPATH, xpath).text
    total_reviews = int(re.sub(r"\D", "", raw_text))
except:
    print("Toplam yorum sayısı okunamadı.")
    driver.quit()
    sys.exit()

# -------------------------------
# DİNAMİK ÖRNEKLEM HESABI
# -------------------------------
calculated_sample = int(total_reviews * 0.10)
TARGET_COUNT = min(calculated_sample, MAX_SAMPLE)

print("\n--- BİLGİ ---")
print(f"Toplam Yorum Sayısı : {total_reviews}")
print(f"Hesaplanan Örneklem (%10): {calculated_sample}")
print(f"Kullanılacak Örneklem   : {TARGET_COUNT}")

# -------------------------------
# SCROLL + SİSTEMATİK ÖRNEKLEME
# -------------------------------
selected_comments = []
scroll_count = 0

while len(selected_comments) < TARGET_COUNT and scroll_count < MAX_SCROLL:
    html = driver.page_source
    doc = BeautifulSoup(html, "html.parser")

    filtered_comments = []
    for c in doc.find_all("span", class_="review-comment"):
        text = c.get_text(strip=True)
        if len(text) <= MAX_LEN:
            filtered_comments.append(text)

    selected_comments = []
    idx = 0
    while idx < len(filtered_comments) and len(selected_comments) < TARGET_COUNT:
        selected_comments.append(filtered_comments[idx])
        idx += STEP

    print(
        f"Scroll {scroll_count + 1} | "
        f"Filtreli: {len(filtered_comments)} | "
        f"Seçilen: {len(selected_comments)}"
    )

    if len(selected_comments) >= TARGET_COUNT:
        break

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(WAIT_SCROLL)
    scroll_count += 1

driver.quit()

# -------------------------------
# TRAIN / TEST AYRIMI
# -------------------------------
test_comments = selected_comments[:TEST_SIZE]
train_comments = selected_comments[TEST_SIZE:]

# -------------------------------
# MASAÜSTÜ YOLU
# -------------------------------
desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

train_path = os.path.join(desktop_path, "train_comments.txt")
test_path = os.path.join(desktop_path, "test_comments.txt")

# -------------------------------
# TRAIN DOSYASI
# -------------------------------
with open(train_path, "w", encoding="utf-8") as f:
    f.write(f"Toplam Yorum Sayısı: {total_reviews}\n")
    f.write(f"Train Veri Sayısı  : {len(train_comments)}\n\n")

    for i, comment in enumerate(train_comments, 1):
        f.write(f"{i}. YORUM:\n{comment}\n\n")

# -------------------------------
# TEST DOSYASI
# -------------------------------
with open(test_path, "w", encoding="utf-8") as f:
    f.write(f"Toplam Yorum Sayısı: {total_reviews}\n")
    f.write(f"Test Veri Sayısı   : {len(test_comments)}\n\n")

    for i, comment in enumerate(test_comments, 1):
        f.write(f"{i}. YORUM:\n{comment}\n\n")

print("\n--- TAMAMLANDI ---")
print(f"Toplam scroll sayısı : {scroll_count}")
print(f"Train dosyası       : {train_path}")
print(f"Test dosyası        : {test_path}")
