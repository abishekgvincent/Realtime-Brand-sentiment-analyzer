# 📈 Real-Time Brand Sentiment Analyzer

A **Streamlit-based Brand Sentiment Analysis Dashboard** that collects real-time Reddit discussions, performs sentiment analysis using **NLTK VADER**, stores historical data in **Elasticsearch**, and visualizes insights through an interactive dashboard.

The application enables users to monitor public sentiment for any brand by combining Reddit data, natural language processing, and powerful analytics.

---

## 🚀 Features

- 🔍 Search any brand (Tesla, Apple, Sony, Starbucks, etc.)
- 📡 Fetch real-time Reddit comments using the Reddit API (PRAW)
- 😊 Perform sentiment analysis with NLTK VADER
- 💾 Store historical sentiment data in Elasticsearch
- 📊 Interactive Streamlit dashboard
- 🥧 Sentiment distribution pie chart
- 📈 Sentiment trend over time
- 📋 View recent Reddit comments
- ⚡ Bulk indexing into Elasticsearch for better performance

---

## 🛠 Tech Stack

### Frontend
- Streamlit
- Plotly

### Backend
- Python

### Database
- Elasticsearch

### APIs
- Reddit API (PRAW)

### NLP
- NLTK VADER Sentiment Analyzer

### Data Processing
- Pandas

---

## 📂 Project Structure

```
Brand-Sentiment-Analyzer/
│
├── app.py                 # Main Streamlit application
├── requirements.txt
├── README.md
└── assets/
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/Brand-Sentiment-Analyzer.git

cd Brand-Sentiment-Analyzer
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 📦 Install Elasticsearch

Download and start Elasticsearch.

Example:

```bash
bin/elasticsearch
```

Ensure Elasticsearch is running on:

```
https://localhost:9200
```

---

## 🔑 Configure Reddit API

Create a Reddit application at:

https://www.reddit.com/prefs/apps

Replace the placeholders in the code:

```python
reddit = praw.Reddit(
    client_id="YOUR_CLIENT_ID",
    client_secret="YOUR_CLIENT_SECRET",
    user_agent="YOUR_USERNAME"
)
```

---

## 🔐 Configure Elasticsearch Credentials

Update:

```python
es = Elasticsearch(
    "https://localhost:9200",
    basic_auth=("USERNAME", "PASSWORD"),
    verify_certs=False
)
```

---

## ▶️ Run the Application

```bash
streamlit run app.py
```

The dashboard will open in your browser:

```
http://localhost:8501
```

---

## 📊 Dashboard Overview

After entering a brand name and clicking **Analyze Brand**, the application performs the following steps:

1. Fetches the latest Reddit discussions.
2. Extracts top comments.
3. Calculates sentiment scores.
4. Stores results in Elasticsearch.
5. Retrieves historical records.
6. Generates interactive analytics.

The dashboard includes:

- Average Sentiment Score
- Total Comments
- Most Active Subreddit
- Sentiment Distribution Pie Chart
- Sentiment Trend Line Chart
- Recent Reddit Comments Table

---

## 🧠 Sentiment Classification

Sentiment is calculated using **NLTK VADER Compound Score**.

| Compound Score | Sentiment |
|---------------|-----------|
| > 0.05 | Positive |
| < -0.05 | Negative |
| Otherwise | Neutral |

---

## 💾 Elasticsearch Index

Index Name:

```
brand_sentiment
```

Each document stores:

```json
{
  "brand": "tesla",
  "comment_text": "...",
  "sentiment": "Positive",
  "score": 0.82,
  "date": "2026-07-26T15:20:10",
  "subreddit": "technology"
}
```

A unique MD5 hash is generated for every comment to prevent duplicate storage.

---

## 📈 Visualizations

The application provides:

- Sentiment Distribution Pie Chart
- Average Sentiment Score Over Time
- KPI Metrics
- Historical Reddit Comment Viewer

---

## 📌 Example Workflow

```
User enters brand name
        │
        ▼
Fetch Reddit Comments
        │
        ▼
Sentiment Analysis (VADER)
        │
        ▼
Store in Elasticsearch
        │
        ▼
Retrieve Historical Data
        │
        ▼
Generate Dashboard
```

---

## 📋 Requirements

- Python 3.10+
- Streamlit
- Elasticsearch
- PRAW
- NLTK
- Plotly
- Pandas

Install all dependencies:

```bash
pip install streamlit pandas plotly praw nltk elasticsearch
```

---

## 🔮 Future Enhancements

- Multi-platform social media analysis (Twitter/X, YouTube, Instagram)
- Transformer-based sentiment models (BERT, RoBERTa)
- Word cloud generation
- Topic modelling
- Live streaming updates
- User authentication
- Export reports (PDF/Excel)
- Brand comparison dashboard
- Geographic sentiment analysis

---

## 👨‍💻 Author

**Abishek G Vincent**

B.Tech Information Technology  
SRM Institute of Science and Technology

---

## 📜 License

This project is intended for educational and research purposes.
