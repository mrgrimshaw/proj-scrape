import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
import re
from urllib.parse import urljoin, urlparse
import trafilatura
from newspaper import Article
import logging

class NewsScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Mining-specific news sources
        self.mining_sources = [
            'https://www.mining.com/feed/',
            'https://www.miningweekly.com/rss/',
            'https://www.mining-journal.com/rss/',
            'https://www.northernminer.com/feed/',
            'https://www.mining.com.au/feed/',
            'https://www.miningreview.com/feed/',
            'https://www.mining-technology.com/rss/',
            'https://www.miningglobal.com/rss/'
        ]
        
        # Keywords for mineral exploration
        self.exploration_keywords = [
            'drilling', 'exploration', 'assay results', 'resource estimate',
            'JORC', '43-101', 'NI 43-101', 'mineral resource', 'ore reserve',
            'drill results', 'sampling', 'geological', 'feasibility study',
            'preliminary economic assessment', 'PEA', 'scoping study',
            'technical report', 'mineralization', 'intercepts', 'grade'
        ]
        
        # Commodity keywords
        self.commodity_keywords = {
            'gold': ['gold', 'Au', 'ounce', 'oz'],
            'silver': ['silver', 'Ag', 'ounce', 'oz'],
            'copper': ['copper', 'Cu', 'copper equivalent'],
            'lithium': ['lithium', 'Li', 'lithium carbonate', 'spodumene'],
            'nickel': ['nickel', 'Ni', 'nickel equivalent'],
            'zinc': ['zinc', 'Zn'],
            'lead': ['lead', 'Pb'],
            'iron': ['iron', 'Fe', 'iron ore'],
            'coal': ['coal', 'thermal coal', 'coking coal'],
            'uranium': ['uranium', 'U', 'U3O8']
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def search_articles(self, start_date, end_date, max_articles=100):
        """
        Search for mineral exploration news articles
        """
        all_articles = []
        
        # Search Google News RSS
        google_articles = self._search_google_news(start_date, end_date)
        all_articles.extend(google_articles)
        
        # Search mining-specific sources
        mining_articles = self._search_mining_sources(start_date, end_date)
        all_articles.extend(mining_articles)
        
        # Remove duplicates and limit results
        unique_articles = self._remove_duplicates(all_articles)
        return unique_articles[:max_articles]

    def _search_google_news(self, start_date, end_date):
        """
        Search Google News RSS for mineral exploration news
        """
        articles = []
        
        # Google News RSS URLs for different search terms
        search_terms = [
            'mineral exploration drilling',
            'JORC resource estimate',
            '43-101 technical report',
            'mining assay results',
            'mineral resource declaration'
        ]
        
        for term in search_terms:
            try:
                # Google News RSS URL
                rss_url = f"https://news.google.com/rss/search?q={term}&hl=en-US&gl=US&ceid=US:en"
                
                feed = feedparser.parse(rss_url)
                
                for entry in feed.entries:
                    try:
                        # Parse publication date
                        pub_date = datetime(*entry.published_parsed[:6])
                        
                        # Check if article is within date range
                        if start_date <= pub_date.date() <= end_date:
                            # Extract article content
                            article_content = self._extract_article_content(entry.link)
                            
                            if article_content and self._is_relevant_article(article_content):
                                article = {
                                    'title': entry.title,
                                    'url': entry.link,
                                    'text': article_content,
                                    'date': pub_date,
                                    'source': 'Google News',
                                    'summary': entry.summary
                                }
                                articles.append(article)
                                
                    except Exception as e:
                        self.logger.warning(f"Error processing Google News entry: {e}")
                        continue
                        
            except Exception as e:
                self.logger.error(f"Error fetching Google News RSS for '{term}': {e}")
                continue
                
        return articles

    def _search_mining_sources(self, start_date, end_date):
        """
        Search mining-specific news sources
        """
        articles = []
        
        for source_url in self.mining_sources:
            try:
                feed = feedparser.parse(source_url)
                
                for entry in feed.entries:
                    try:
                        # Parse publication date
                        pub_date = datetime(*entry.published_parsed[:6])
                        
                        # Check if article is within date range
                        if start_date <= pub_date.date() <= end_date:
                            # Extract article content
                            article_content = self._extract_article_content(entry.link)
                            
                            if article_content and self._is_relevant_article(article_content):
                                article = {
                                    'title': entry.title,
                                    'url': entry.link,
                                    'text': article_content,
                                    'date': pub_date,
                                    'source': urlparse(source_url).netloc,
                                    'summary': entry.summary
                                }
                                articles.append(article)
                                
                    except Exception as e:
                        self.logger.warning(f"Error processing mining source entry: {e}")
                        continue
                        
            except Exception as e:
                self.logger.error(f"Error fetching mining source RSS '{source_url}': {e}")
                continue
                
        return articles

    def _extract_article_content(self, url):
        """
        Extract article content from URL using multiple methods
        """
        try:
            # Try trafilatura first
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                text = trafilatura.extract(downloaded, include_links=True, include_images=True)
                if text and len(text) > 100:
                    return text
            
            # Fallback to newspaper3k
            article = Article(url)
            article.download()
            article.parse()
            
            if article.text and len(article.text) > 100:
                return article.text
            
            # Fallback to BeautifulSoup
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text if len(text) > 100 else None
            
        except Exception as e:
            self.logger.warning(f"Error extracting content from {url}: {e}")
            return None

    def _is_relevant_article(self, text):
        """
        Check if article is relevant to mineral exploration
        """
        text_lower = text.lower()
        
        # Check for exploration keywords
        exploration_matches = sum(1 for keyword in self.exploration_keywords 
                                if keyword.lower() in text_lower)
        
        # Check for commodity keywords
        commodity_matches = sum(1 for commodity, keywords in self.commodity_keywords.items()
                              for keyword in keywords if keyword.lower() in text_lower)
        
        # Article is relevant if it has exploration keywords and commodity mentions
        return exploration_matches >= 2 and commodity_matches >= 1

    def _remove_duplicates(self, articles):
        """
        Remove duplicate articles based on URL and title similarity
        """
        seen_urls = set()
        seen_titles = set()
        unique_articles = []
        
        for article in articles:
            url = article['url']
            title = article['title'].lower()
            
            # Check for exact URL match
            if url in seen_urls:
                continue
                
            # Check for similar titles (simple similarity check)
            title_words = set(title.split())
            is_duplicate = False
            
            for seen_title in seen_titles:
                seen_words = set(seen_title.split())
                similarity = len(title_words.intersection(seen_words)) / len(title_words.union(seen_words))
                if similarity > 0.8:  # 80% similarity threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_urls.add(url)
                seen_titles.add(title)
                unique_articles.append(article)
        
        return unique_articles

    def search_project_context(self, project_name, location):
        """
        Search for additional context about a specific project
        """
        context_articles = []
        
        # Search terms for project context
        search_terms = [
            f'"{project_name}"',
            f'"{location}" mining',
            f'"{location}" exploration',
            f'"{project_name}" community',
            f'"{project_name}" environmental'
        ]
        
        for term in search_terms:
            try:
                rss_url = f"https://news.google.com/rss/search?q={term}&hl=en-US&gl=US&ceid=US:en"
                feed = feedparser.parse(rss_url)
                
                for entry in feed.entries[:5]:  # Limit to 5 articles per search term
                    try:
                        article_content = self._extract_article_content(entry.link)
                        
                        if article_content:
                            article = {
                                'title': entry.title,
                                'url': entry.link,
                                'text': article_content,
                                'date': datetime(*entry.published_parsed[:6]),
                                'source': 'Google News',
                                'search_term': term
                            }
                            context_articles.append(article)
                            
                    except Exception as e:
                        self.logger.warning(f"Error processing context article: {e}")
                        continue
                        
            except Exception as e:
                self.logger.error(f"Error searching for project context: {e}")
                continue
                
        return context_articles 