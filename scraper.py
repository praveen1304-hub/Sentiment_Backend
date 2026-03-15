
import os

import time

from selenium import webdriver

from selenium.webdriver.chrome.service import Service

from selenium.webdriver.chrome.options import Options

from selenium.webdriver.common.by import By

from webdriver_manager.chrome import ChromeDriverManager

from textblob import TextBlob



def analyze_sentiment(text):

    """Neural sentiment mapper."""

    score = TextBlob(text).sentiment.polarity

    if score > 0.15: return "Positive"

    if score < -0.15: return "Negative"

    return "Neutral"



def scrape_data(url):

    options = Options()

    options.add_argument("--headless=new")

    options.add_argument("--no-sandbox")

    options.add_argument("--disable-dev-shm-usage")

    options.add_argument("--disable-gpu") # Disable GPU to stop media errors

    options.add_argument("--mute-audio")  # Prevents audio decoder errors

    options.add_argument("--log-level=3") # Suppresses those annoying ERROR:media logs

    #options.add_argument("--disable-blink-features=AutomationControlled") # Evade bot detection

    options.add_argument("--silent")

    options.add_experimental_option('excludeSwitches', ['enable-logging'])

    options.page_load_strategy = 'eager'

    # High-quality User-Agent to prevent 'Bot Detected' screens

    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")

    options.add_experimental_option("prefs", {"profile.managed_default_content_settings.images": 2})



    path = ChromeDriverManager().install()

    driver = webdriver.Chrome(service=Service(path), options=options)

    driver.set_page_load_timeout(35)



    try:

        driver.get(url)

        time.sleep(3)



        # Detect platform

        is_amazon = "amazon" in url.lower()

       

        # --- AUTO-SCROLL (Crucial for Flipkart reviews to load) ---

        driver.execute_script("window.scrollBy(0, 1000);")

        time.sleep(1)



        # 1. Scrape Product Name

        try:

            name_selector = "#productTitle" if is_amazon else ".B_NuCI"

            name = driver.find_element(By.CSS_SELECTOR, name_selector).text.strip()[:60] + "..."

        except:

            name = "Product Target Identified"



        # 2. Scrape Price (Dual Logic)

        try:

            if is_amazon:

                price_val = driver.find_element(By.CSS_SELECTOR, ".a-price-whole").text.strip()

            else:

                # Flipkart uses specific classes for current price

                price_val = driver.find_element(By.XPATH, "//div[contains(@class, '_30jeq3')] | //div[contains(@class, '_16Jk6d')]").text.strip()

           

            price = "₹" + price_val.replace("₹", "").replace(",", "")

        except:

            price = "Price Unavailable"



        # 3. Scrape Image

        try:

            img_selector = "#landingImage" if is_amazon else "img._396cs4"

            image = driver.find_element(By.CSS_SELECTOR, img_selector).get_attribute("src")

        except:

            image = "https://via.placeholder.com/400?text=VoxaLux+Visual+Missing"



        # 4. Neural Sentiment Scan

        try:

            if is_amazon:

                rev_els = driver.find_elements(By.CSS_SELECTOR, 'span[data-hook="review-body"]')

            else:

                rev_els = driver.find_elements(By.XPATH, "//div[@class='t-qe3P'] | //div[contains(@class, 'qwj99L')]")

           

            raw_results = [analyze_sentiment(el.text) for el in rev_els[:20]]

        except:

            raw_results = []



        if not raw_results: raw_results = ["Neutral"]



        pos, neu, neg = raw_results.count("Positive"), raw_results.count("Neutral"), raw_results.count("Negative")

        total = len(raw_results)



        # 5. VOXALUX PURCHASING VERDICT

        sentiment_score = ((pos * 1) + (neu * 0.5)) / total * 100



        if sentiment_score >= 72:

            decision = "YES, PURCHASE NOW"

            reason = f"Elite performance! {pos} out of {total} nodes analyzed show peak user satisfaction."

        elif sentiment_score >= 48:

            decision = "CONSIDER (WAIT FOR SALE)"

            reason = "Operational but flawed. Mixed user signals detected in current sentiment cluster."

        else:

            decision = "DO NOT PURCHASE"

            reason = "High failure rate. Negative sentiment dominates recent user interactions."



        return {

            "productName": name,

            "price": price,

            "imageUrl": image,

            "positive": pos,

            "neutral": neu,

            "negative": neg,

            "totalAnalyzed": total,

            "decision": decision,

            "reason": reason,

            "platform": "AMAZON" if is_amazon else "FLIPKART"

        }

    finally:

        driver.quit() 