import streamlit as st
import pandas as pd
import plotly.express as px
import praw
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from elasticsearch import Elasticsearch
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import hashlib
from elasticsearch import helpers
import time

# --- 1. CONFIGURATION & CONNECTIONS ---

# Page config
st.set_page_config(page_title="Brand Sentiment Dashboard", page_icon="📈", layout="wide")

# Connect to Elasticsearch
# This assumes it's running on http://localhost:9200
try:
    from elasticsearch import Elasticsearch

    es = Elasticsearch(
        "https://localhost:9200",
        basic_auth=("<username>", "<PASSWORD>"),
        verify_certs=False
    )

    if not es.ping():
        st.error("Connection to Elasticsearch failed! Please make sure it's running.")
        st.stop()
except Exception as e:
    st.error(f"Could not connect to Elasticsearch: {e}")
    st.info("Please make sure Elasticsearch is running on http://localhost:9200 (see Terminal 1)")
    st.stop()

# Connect to Reddit API
# *** IMPORTANT: FILL IN YOUR OWN API KEYS HERE ***
try:
    reddit = praw.Reddit(
        client_id="<FILL>",
        client_secret="<FILL>",
        user_agent="<user_name>" # Put your Reddit username here
    )
    # Test the connection
    reddit.user.me()
except Exception as e:
    st.error(f"Failed to connect to Reddit API: {e}")
    st.info("Please make sure your PRAW credentials in the script are correct.")
    st.stop()

# Initialize Sentiment Analyzer
@st.cache_resource
def get_sia():
    # We cache this so it only loads the model once
    return SentimentIntensityAnalyzer()

sia = get_sia()

# --- 2. HELPER FUNCTIONS (The "Backend" Logic) ---

def fetch_new_data(brand_name, limit=10):
    data = []
    st.write(f"Fetching {limit} recent posts about '{brand_name}'...")

    for submission in reddit.subreddit("all").search(brand_name, limit=limit):
        submission.comments.replace_more(limit=0)  # don’t expand comment tree
        top_comments = submission.comments[:10]  # only first 10 comments

        for comment in top_comments:
            score_data = sia.polarity_scores(comment.body)
            data.append({
                "brand": brand_name.lower(),
                "comment": comment.body,
                "score": score_data['compound'],
                "sentiment": get_sentiment(score_data['compound']),
                "date": datetime.utcfromtimestamp(comment.created_utc),
                "subreddit": comment.subreddit.display_name
            })

    return pd.DataFrame(data)


def get_sentiment(score):
    if score > 0.05: return 'Positive'
    elif score < -0.05: return 'Negative'
    else: return 'Neutral'

def save_to_es(df):
    """Efficiently save DataFrame to Elasticsearch using bulk API."""
    if df.empty:
        st.info("No new data to save.")
        return

    st.write(f"💾 Saving {len(df)} comments to Elasticsearch...")

    # Ensure index exists before saving
    index_name = "brand_sentiment"
    if not es.indices.exists(index=index_name):
        es.indices.create(index=index_name)

    # Prepare bulk upload actions
    actions = []
    for _, row in df.iterrows():
        doc_id = hashlib.md5((str(row['date']) + row['comment']).encode()).hexdigest()
        actions.append({
            "_index": index_name,
            "_id": doc_id,
            "_source": {
                "brand": row["brand"],
                "comment_text": row["comment"],
                "sentiment": row["sentiment"],
                "score": row["score"],
                "date": row["date"],
                "subreddit": row["subreddit"]
            }
        })

    try:
        success, _ = helpers.bulk(es, actions, raise_on_error=False)
        st.success(f" Successfully saved {success} new comments to Elasticsearch.")
    except Exception as e:
        st.error(f" Failed to save data to Elasticsearch: {e}")


def load_from_es(brand_name):
    """Loads ALL historical data for a brand from Elasticsearch."""
    st.write(f" Loading all historical data for '{brand_name}' from database...")

    query = {
        "query": {
            "term": {  # <-- use 'term' for exact match
                "brand.keyword": brand_name.lower()
            }
        },
        "_source": ["date", "sentiment", "score", "comment_text", "subreddit", "brand"],
        "size": 10000
    }

    try:
        res = es.search(index="brand_sentiment", body=query)
    except Exception as e:
        if "index_not_found_exception" in str(e):
            st.warning("No existing index found yet. Starting fresh...")
            return pd.DataFrame()
        st.error(f"Error querying Elasticsearch: {e}")
        return pd.DataFrame()

    hits = res['hits']['hits']
    if not hits:
        st.warning(" No existing records found for this brand (maybe first time).")
        return pd.DataFrame()

    data = [hit['_source'] for hit in hits]
    df = pd.DataFrame(data)
    df = df.rename(columns={'comment_text': 'comment'})
    df['date'] = pd.to_datetime(df['date'])
    return df



# --- 3. THE FRONTEND (Streamlit App) ---

st.title("Real-Time Brand Sentiment Analyzer 📈")
st.markdown("Enter a brand name to fetch new data from Reddit, save it to Elasticsearch, and view the complete analytical report.")

# User Input
brand_input = st.text_input("Enter Brand Name (e.g., 'Tesla', 'Starbucks', 'Sony')")

if st.button("Analyze Brand"):
    if not brand_input:
        st.warning("Please enter a brand name.")
    else:
        st.subheader(f"🔍 Analyzing '{brand_input}' in real time...")

        # --- Create progress UI elements ---
        progress_bar = st.progress(0)
        status_text = st.empty()

        try:
            # Step 1: Fetch Data
            status_text.text("⏳ Fetching latest Reddit comments...")
            new_data_df = fetch_new_data(brand_input)
            progress_bar.progress(0.25)

            # Step 2: Save to Elasticsearch
            status_text.text("💾 Saving data to Elasticsearch (Big Data store)...")
            save_to_es(new_data_df)
            progress_bar.progress(0.50)

            # Step 3: Load all data from Elasticsearch
            status_text.text("📦 Loading all data for analysis...")
            all_data_df = load_from_es(brand_input)
            progress_bar.progress(0.75)

            # Step 4: Build visual dashboard
            status_text.text("📊 Generating analytics and charts...")
            time.sleep(1)  # Just to simulate processing delay for better UX
            progress_bar.progress(1.0)
            status_text.text("✅ Analysis Complete!")

        except Exception as e:
            st.error(f"❌ Error during analysis: {e}")
            st.stop()

        # --- Show results ---
        if all_data_df.empty:
            st.error("No data found for this brand, or an error occurred.")
        else:
            st.success(f"Analysis Complete! Found {len(all_data_df)} total comments for '{brand_input}'.")

            st.header("Overall Analytics")
            sentiment_counts = all_data_df['sentiment'].value_counts()
            avg_score = all_data_df['score'].mean()

            col1, col2, col3 = st.columns(3)
            col1.metric("Average Score", f"{avg_score:.3f}")
            col2.metric("Total Comments", len(all_data_df))
            col3.metric("Most Active Subreddit", all_data_df['subreddit'].mode()[0])

            st.header("Sentiment Breakdown")
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Sentiment Distribution")
                fig_pie = px.pie(
                    sentiment_counts,
                    values=sentiment_counts.values,
                    names=sentiment_counts.index,
                    color=sentiment_counts.index,
                    color_discrete_map={'Positive':'#00B28C', 'Negative':'#FF4B4B', 'Neutral':'#4B8BFF'}
                )
                st.plotly_chart(fig_pie, use_container_width=True)

            with col2:
                st.subheader("Sentiment Over Time")
                all_data_df = all_data_df.sort_values(by='date')
                df_time = all_data_df.set_index('date').resample('D')['score'].mean().reset_index()

                fig_line = px.line(df_time, x='date', y='score', title='Average Sentiment Score Per Day')
                st.plotly_chart(fig_line, use_container_width=True)

            st.header("Recent Comments")
            st.dataframe(
                all_data_df[['date', 'sentiment', 'score', 'comment', 'subreddit']].sort_values(by='date', ascending=False),
                use_container_width=True
            )
