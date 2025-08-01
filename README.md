# Mineral Exploration News Monitor

A modular system for monitoring mineral exploration activities, drilling programs, and resource declarations from online news sources.

## Features

- **News Scraping**: Automated collection from Google News RSS and mining-specific sources
- **Entity Extraction**: AI-powered extraction of companies, projects, commodities, and locations
- **Data Processing**: Intelligent filtering and normalization of extracted data
- **Interactive Dashboard**: Streamlit-based UI with filtering and analytics
- **Google Drive Integration**: Automatic CSV upload to Google Drive
- **Modular Architecture**: Easy to extend and customize

## Installation

1. **Clone or download the project**
2. **Install Python dependencies**:
   `ash
   pip install -r requirements.txt
   `
3. **Install spaCy English model**:
   `ash
   python -m spacy download en_core_web_sm
   `
4. **Run setup tests**:
   `ash
   python test_setup.py
   `

## Quick Start

### Option 1: Run with batch file (Windows)
Double-click un_app.bat

### Option 2: Manual start
`ash
streamlit run app.py
`

## Google Drive Setup

1. Create a Google Cloud project
2. Enable Google Drive API
3. Create OAuth 2.0 credentials
4. Download as credentials.json
5. Place in project directory

## Project Structure

`
mineral_news_monitor/
 app.py                 # Main Streamlit application
 requirements.txt       # Python dependencies
 modules/              # Core functionality modules
    news_scraper.py   # News collection and parsing
    entity_extractor.py # AI entity extraction
    data_processor.py # Data processing and normalization
    google_drive_handler.py # Google Drive integration
 test_setup.py         # Setup verification
 setup.py              # Automated setup script
 run_app.bat           # Windows launcher
 README.md             # This file
`

## Usage

1. **Launch the application**
2. **Configure search parameters** in the sidebar:
   - Date range (default: last 30 days)
   - Commodities filter
   - Countries filter
3. **Click "Search News"** to start collection
4. **View results** in the main dashboard
5. **Download CSV** or upload to Google Drive

## Configuration

### News Sources
Edit modules/news_scraper.py to add/remove news sources:
- Google News RSS
- Mining.com
- Mining Weekly
- Mining Journal
- And more...

### Entity Extraction
Customize patterns in modules/entity_extractor.py:
- Company name patterns
- Commodity keywords
- Location extraction rules
- Management title patterns

## Troubleshooting

### Common Issues

1. **spaCy model not found**:
   `ash
   python -m spacy download en_core_web_sm
   `

2. **Google Drive authentication**:
   - Ensure credentials.json is in project directory
   - Check Google Cloud project settings

3. **News scraping errors**:
   - Check internet connection
   - Verify news source URLs are accessible

### Logs
Check console output for detailed error messages and debugging information.

## API Reference

### NewsScraper
- search_articles(start_date, end_date): Search for articles
- search_project_context(project_name, location): Find related news

### EntityExtractor
- extract_entities(text): Extract all entities from text
- extract_project_context(text, project_name): Extract project-specific context

### DataProcessor
- process_article(article, entities): Process single article
- create_summary_dataframe(articles): Create summary DataFrame

### GoogleDriveHandler
- upload_csv(df, filename): Upload DataFrame as CSV
- list_files(folder_name): List files in folder

## Future Enhancements

- [ ] OpenAI/HuggingFace integration for better NLP
- [ ] Real-time monitoring with notifications
- [ ] Advanced analytics and trend analysis
- [ ] Map visualization of project locations
- [ ] Social media sentiment analysis
- [ ] Automated report generation
- [ ] Machine learning for relevance scoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and research purposes.

## Support

For issues and questions, please check the troubleshooting section or create an issue in the repository.
"# proj-scrape" 
"# proj-scrape" 
