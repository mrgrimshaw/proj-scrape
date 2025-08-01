import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from modules.news_scraper import NewsScraper
from modules.entity_extractor import EntityExtractor
from modules.data_processor import DataProcessor
from modules.google_drive_handler import GoogleDriveHandler

# Page configuration
st.set_page_config(
    page_title="Mineral Exploration News Monitor",
    page_icon="⛏️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'news_data' not in st.session_state:
    st.session_state.news_data = pd.DataFrame()
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = pd.DataFrame()

def main():
    st.title("⛏️ Mineral Exploration News Monitor")
    st.markdown("Monitor mineral exploration activities, drilling programs, and resource declarations")
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🔧 Controls")
        
        # Date range filter
        st.subheader("Date Range")
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        date_start = st.date_input(
            "Start Date",
            value=start_date,
            max_value=end_date
        )
        date_end = st.date_input(
            "End Date", 
            value=end_date,
            max_value=end_date
        )
        
        # Commodity filter
        st.subheader("Commodity Filter")
        commodities = st.multiselect(
            "Select Commodities",
            ["All", "Gold", "Silver", "Copper", "Lithium", "Nickel", "Zinc", "Lead", "Iron", "Coal", "Uranium"],
            default="All"
        )
        
        # Country filter
        st.subheader("Country Filter")
        countries = st.multiselect(
            "Select Countries",
            ["All", "Australia", "Canada", "USA", "South Africa", "Chile", "Peru", "Brazil", "China", "Russia"],
            default="All"
        )
        
        # Search button
        if st.button("🔍 Search News", type="primary"):
            with st.spinner("Searching for news articles..."):
                search_news(date_start, date_end, commodities, countries)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📊 News Results")
        
        if not st.session_state.processed_data.empty:
            # Display filtered data
            filtered_data = filter_data(st.session_state.processed_data, commodities, countries)
            
            # Show summary statistics
            st.subheader("Summary Statistics")
            col_stats1, col_stats2, col_stats3, col_stats4 = st.columns(4)
            
            with col_stats1:
                st.metric("Total Articles", len(filtered_data))
            with col_stats2:
                st.metric("Companies", filtered_data['company_name'].nunique())
            with col_stats3:
                st.metric("Projects", filtered_data['project_name'].nunique())
            with col_stats4:
                st.metric("Commodities", filtered_data['commodity'].nunique())
            
            # Display data table
            st.dataframe(
                filtered_data[['company_name', 'project_name', 'commodity', 'location', 'date', 'title']],
                use_container_width=True,
                hide_index=True
            )
            
            # Download options
            st.subheader("📥 Download Options")
            col_dl1, col_dl2 = st.columns(2)
            
            with col_dl1:
                csv_data = filtered_data.to_csv(index=False)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"mineral_news_{timestamp}.csv"
                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name=filename,
                    mime="text/csv"
                )
            
            with col_dl2:
                # Google Drive upload
                if st.button("Upload to Google Drive"):
                    upload_to_drive(filtered_data)
        else:
            st.info("No news data available. Use the sidebar to search for articles.")
    
    with col2:
        st.header("📈 Analytics")
        
        if not st.session_state.processed_data.empty:
            # Commodity distribution
            st.subheader("Commodity Distribution")
            commodity_counts = st.session_state.processed_data['commodity'].value_counts()
            st.bar_chart(commodity_counts)
            
            # Recent activity timeline
            st.subheader("Recent Activity")
            recent_articles = st.session_state.processed_data.head(5)
            for _, article in recent_articles.iterrows():
                with st.expander(f"{article['company_name']} - {article['title'][:50]}..."):
                    st.write(f"**Project:** {article['project_name']}")
                    st.write(f"**Commodity:** {article['commodity']}")
                    st.write(f"**Date:** {article['date']}")
                    st.write(f"**Location:** {article['location']}")

def search_news(date_start, date_end, commodities, countries):
    """Search for news articles based on criteria"""
    try:
        # Initialize components
        scraper = NewsScraper()
        extractor = EntityExtractor()
        processor = DataProcessor()
        
        # Search for articles
        articles = scraper.search_articles(date_start, date_end)
        
        if articles:
            # Extract entities from articles
            processed_articles = []
            for article in articles:
                entities = extractor.extract_entities(article['text'])
                processed_article = processor.process_article(article, entities)
                processed_articles.append(processed_article)
            
            # Create DataFrame
            df = pd.DataFrame(processed_articles)
            st.session_state.news_data = df
            st.session_state.processed_data = df
            
            st.success(f"Found {len(df)} articles")
        else:
            st.warning("No articles found for the specified criteria")
            
    except Exception as e:
        st.error(f"Error searching for news: {str(e)}")

def filter_data(data, commodities, countries):
    """Filter data based on selected criteria"""
    filtered = data.copy()
    
    # Filter by commodities
    if "All" not in commodities and commodities:
        filtered = filtered[filtered['commodity'].isin(commodities)]
    
    # Filter by countries
    if "All" not in countries and countries:
        filtered = filtered[filtered['country'].isin(countries)]
    
    return filtered

def upload_to_drive(data):
    """Upload data to Google Drive"""
    try:
        drive_handler = GoogleDriveHandler()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"mineral_news_{timestamp}.csv"
        drive_handler.upload_csv(data, filename)
        st.success(f"Successfully uploaded {filename} to Google Drive")
    except Exception as e:
        st.error(f"Error uploading to Google Drive: {str(e)}")

if __name__ == "__main__":
    main() 