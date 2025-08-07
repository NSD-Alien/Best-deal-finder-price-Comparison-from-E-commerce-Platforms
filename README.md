# 🛒 Best Deal Finder - Price Comparison from E-commerce Platforms

This is a web platform designed to simplify online shopping by scraping data from multiple e-commerce websites like  from **Startech**, **Pickaboo**, and **Rokomari** etc and organizing it for easy comparison. Built using **Python, Django**, and **Web Scraping**, this project aims to simplify smart shopping by comparing product prices in real-time.

---

## 🚀 Features

- 🔍 Search any product once and get prices from multiple e-commerce platforms.
- 📊 Real-time price comparison between Startech,Daraz, Pickaboo, and Rokomari.
- 🌐 Clean and user-friendly web interface.
- 🔐 Safe, secure, and optimized scraping methods.
- 📱 Mobile responsive design.

---

## 📷 Screenshots

> *(Add screenshots here if you have them: homepage, search results page, etc.)*

---

## 🛠️ Tech Stack

- **Frontend:** HTML, Tailwind CSS, and JavaScript
- **Backend:** Django (Python)
- **Web Scraping:** `Scrapy`
- **Database:** postgresql 
- **Version Control:** Git & GitHub

---

## 📦 Installation & Setup

```bash
# 1. Clone the repository
git clone git@github.com:NSD-Alien/Best-deal-finder-price-Comparison-from-E-commerce-Platforms.git
cd Best-deal-finder-price-Comparison-from-E-commerce-Platforms

# 2. Create and activate virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # for macOS/Linux
venv\Scripts\activate     # for Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py makemigrations
python manage.py migrate

# 5. Run the server
python manage.py runserver
