import pandas as pd
from datetime import datetime
from typing import Dict, List, Any
import re
import logging

class DataProcessor:
    def __init__(self):
        """
        Initialize the data processor
        """
        # Country mapping for location normalization
        self.country_mapping = {
            'australia': 'Australia',
            'canada': 'Canada',
            'usa': 'USA',
            'united states': 'USA',
            'south africa': 'South Africa',
            'chile': 'Chile',
            'peru': 'Peru',
            'brazil': 'Brazil',
            'china': 'China',
            'russia': 'Russia',
            'mexico': 'Mexico',
            'ghana': 'Ghana',
            'tanzania': 'Tanzania',
            'drc': 'DRC',
            'congo': 'DRC',
            'zambia': 'Zambia',
            'namibia': 'Namibia',
            'botswana': 'Botswana',
            'zimbabwe': 'Zimbabwe',
            'mali': 'Mali',
            'burkina faso': 'Burkina Faso',
            'senegal': 'Senegal',
            'ivory coast': 'Ivory Coast',
            'cote d\'ivoire': 'Ivory Coast',
            'guinea': 'Guinea',
            'liberia': 'Liberia',
            'sierra leone': 'Sierra Leone',
            'nigeria': 'Nigeria',
            'cameroon': 'Cameroon',
            'gabon': 'Gabon',
            'equatorial guinea': 'Equatorial Guinea',
            'angola': 'Angola',
            'mozambique': 'Mozambique',
            'madagascar': 'Madagascar',
            'mauritania': 'Mauritania',
            'algeria': 'Algeria',
            'morocco': 'Morocco',
            'tunisia': 'Tunisia',
            'egypt': 'Egypt',
            'sudan': 'Sudan',
            'ethiopia': 'Ethiopia',
            'kenya': 'Kenya',
            'uganda': 'Uganda',
            'rwanda': 'Rwanda',
            'burundi': 'Burundi',
            'central african republic': 'Central African Republic',
            'chad': 'Chad',
            'niger': 'Niger',
            'benin': 'Benin',
            'togo': 'Togo',
            'gambia': 'Gambia',
            'guinea-bissau': 'Guinea-Bissau',
            'cape verde': 'Cape Verde',
            'sao tome and principe': 'Sao Tome and Principe',
            'seychelles': 'Seychelles',
            'comoros': 'Comoros',
            'djibouti': 'Djibouti',
            'eritrea': 'Eritrea',
            'somalia': 'Somalia',
            'south sudan': 'South Sudan'
        }
        
        # Commodity normalization
        self.commodity_mapping = {
            'gold': 'Gold',
            'au': 'Gold',
            'silver': 'Silver',
            'ag': 'Silver',
            'copper': 'Copper',
            'cu': 'Copper',
            'lithium': 'Lithium',
            'li': 'Lithium',
            'nickel': 'Nickel',
            'ni': 'Nickel',
            'zinc': 'Zinc',
            'zn': 'Zinc',
            'lead': 'Lead',
            'pb': 'Lead',
            'iron': 'Iron',
            'fe': 'Iron',
            'coal': 'Coal',
            'uranium': 'Uranium',
            'u': 'Uranium',
            'platinum': 'Platinum',
            'pt': 'Platinum',
            'palladium': 'Palladium',
            'pd': 'Palladium',
            'rhodium': 'Rhodium',
            'rh': 'Rhodium',
            'cobalt': 'Cobalt',
            'co': 'Cobalt',
            'manganese': 'Manganese',
            'mn': 'Manganese',
            'chromium': 'Chromium',
            'cr': 'Chromium',
            'vanadium': 'Vanadium',
            'v': 'Vanadium',
            'tungsten': 'Tungsten',
            'w': 'Tungsten',
            'molybdenum': 'Molybdenum',
            'mo': 'Molybdenum',
            'tin': 'Tin',
            'sn': 'Tin',
            'aluminum': 'Aluminum',
            'al': 'Aluminum',
            'bauxite': 'Bauxite',
            'phosphate': 'Phosphate',
            'potash': 'Potash',
            'diamond': 'Diamond',
            'diamonds': 'Diamond',
            'gemstones': 'Gemstones',
            'rare earth': 'Rare Earth',
            'rare earths': 'Rare Earth',
            'ree': 'Rare Earth'
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def process_article(self, article: Dict[str, Any], entities: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Process a single article and its extracted entities
        """
        processed = {
            'title': article.get('title', ''),
            'url': article.get('url', ''),
            'date': article.get('date', datetime.now()),
            'source': article.get('source', ''),
            'summary': article.get('summary', ''),
            'text': article.get('text', ''),
            'company_name': self._extract_primary_company(entities.get('companies', [])),
            'project_name': self._extract_primary_project(entities.get('projects', [])),
            'commodity': self._extract_primary_commodity(entities.get('commodities', [])),
            'location': self._extract_primary_location(entities.get('locations', [])),
            'country': self._extract_country(entities.get('locations', [])),
            'management': '; '.join(entities.get('management', [])),
            'resource_standards': '; '.join(entities.get('resource_standards', [])),
            'measurements': '; '.join(entities.get('measurements', [])),
            'all_companies': '; '.join(entities.get('companies', [])),
            'all_projects': '; '.join(entities.get('projects', [])),
            'all_commodities': '; '.join(entities.get('commodities', [])),
            'all_locations': '; '.join(entities.get('locations', [])),
            'has_jorc': 'JORC' in ' '.join(entities.get('resource_standards', [])),
            'has_43_101': '43-101' in ' '.join(entities.get('resource_standards', [])),
            'exploration_activity': self._detect_exploration_activity(article.get('text', '')),
            'resource_declaration': self._detect_resource_declaration(article.get('text', ''))
        }
        
        return processed

    def _extract_primary_company(self, companies: List[str]) -> str:
        """
        Extract the primary company from the list
        """
        if not companies:
            return ''
        
        # Prioritize companies with stock exchange suffixes
        exchange_suffixes = ['.ASX', '.TSX', '.TSXV', '.OTC', '.NYSE', '.NASDAQ', '.JSE', '.LSE']
        
        for company in companies:
            if any(suffix in company.upper() for suffix in exchange_suffixes):
                return company
        
        # Return the first company if no exchange suffixes found
        return companies[0]

    def _extract_primary_project(self, projects: List[str]) -> str:
        """
        Extract the primary project from the list
        """
        if not projects:
            return ''
        
        # Prioritize projects with specific indicators
        priority_indicators = ['project', 'mine', 'deposit']
        
        for project in projects:
            if any(indicator in project.lower() for indicator in priority_indicators):
                return project
        
        return projects[0]

    def _extract_primary_commodity(self, commodities: List[str]) -> str:
        """
        Extract the primary commodity from the list
        """
        if not commodities:
            return ''
        
        # Normalize and find the most common commodity
        normalized = []
        for commodity in commodities:
            commodity_lower = commodity.lower()
            for key, value in self.commodity_mapping.items():
                if key in commodity_lower:
                    normalized.append(value)
                    break
        
        if normalized:
            # Return the most frequent commodity
            from collections import Counter
            counter = Counter(normalized)
            return counter.most_common(1)[0][0]
        
        return commodities[0] if commodities else ''

    def _extract_primary_location(self, locations: List[str]) -> str:
        """
        Extract the primary location from the list
        """
        if not locations:
            return ''
        
        # Prioritize locations that look like specific places rather than countries
        for location in locations:
            location_lower = location.lower()
            # Skip if it's a country
            if location_lower in self.country_mapping:
                continue
            # Prefer locations with multiple words (likely specific places)
            if len(location.split()) > 1:
                return location
        
        return locations[0]

    def _extract_country(self, locations: List[str]) -> str:
        """
        Extract country from locations
        """
        for location in locations:
            location_lower = location.lower()
            if location_lower in self.country_mapping:
                return self.country_mapping[location_lower]
        
        return ''

    def _detect_exploration_activity(self, text: str) -> str:
        """
        Detect type of exploration activity mentioned
        """
        text_lower = text.lower()
        
        activities = []
        
        if any(word in text_lower for word in ['drilling', 'drill', 'drilled']):
            activities.append('Drilling')
        
        if any(word in text_lower for word in ['sampling', 'sample', 'assays', 'assay results']):
            activities.append('Sampling')
        
        if any(word in text_lower for word in ['exploration', 'exploratory']):
            activities.append('Exploration')
        
        if any(word in text_lower for word in ['feasibility study', 'feasibility']):
            activities.append('Feasibility Study')
        
        if any(word in text_lower for word in ['scoping study', 'scoping']):
            activities.append('Scoping Study')
        
        if any(word in text_lower for word in ['preliminary economic assessment', 'pea']):
            activities.append('PEA')
        
        return '; '.join(activities) if activities else ''

    def _detect_resource_declaration(self, text: str) -> str:
        """
        Detect if article mentions resource declarations
        """
        text_lower = text.lower()
        
        declarations = []
        
        if any(word in text_lower for word in ['mineral resource', 'mineral resources']):
            declarations.append('Mineral Resource')
        
        if any(word in text_lower for word in ['ore reserve', 'ore reserves']):
            declarations.append('Ore Reserve')
        
        if any(word in text_lower for word in ['measured', 'indicated', 'inferred']):
            declarations.append('Resource Classification')
        
        if any(word in text_lower for word in ['proven', 'probable']):
            declarations.append('Reserve Classification')
        
        return '; '.join(declarations) if declarations else ''

    def create_summary_dataframe(self, articles: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create a summary DataFrame from processed articles
        """
        if not articles:
            return pd.DataFrame()
        
        df = pd.DataFrame(articles)
        
        # Convert date column to datetime if it's not already
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        # Sort by date (newest first)
        if 'date' in df.columns:
            df = df.sort_values('date', ascending=False)
        
        return df

    def filter_articles_by_criteria(self, df: pd.DataFrame, 
                                  commodities: List[str] = None,
                                  countries: List[str] = None,
                                  date_range: tuple = None) -> pd.DataFrame:
        """
        Filter articles based on criteria
        """
        filtered_df = df.copy()
        
        # Filter by commodities
        if commodities and 'All' not in commodities:
            filtered_df = filtered_df[filtered_df['commodity'].isin(commodities)]
        
        # Filter by countries
        if countries and 'All' not in countries:
            filtered_df = filtered_df[filtered_df['country'].isin(countries)]
        
        # Filter by date range
        if date_range and len(date_range) == 2:
            start_date, end_date = date_range
            if 'date' in filtered_df.columns:
                filtered_df = filtered_df[
                    (filtered_df['date'].dt.date >= start_date) & 
                    (filtered_df['date'].dt.date <= end_date)
                ]
        
        return filtered_df

    def generate_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate statistics from the processed data
        """
        if df.empty:
            return {}
        
        stats = {
            'total_articles': len(df),
            'unique_companies': df['company_name'].nunique(),
            'unique_projects': df['project_name'].nunique(),
            'unique_commodities': df['commodity'].nunique(),
            'unique_countries': df['country'].nunique(),
            'articles_with_jorc': df['has_jorc'].sum(),
            'articles_with_43_101': df['has_43_101'].sum(),
            'date_range': {
                'start': df['date'].min().strftime('%Y-%m-%d') if 'date' in df.columns else '',
                'end': df['date'].max().strftime('%Y-%m-%d') if 'date' in df.columns else ''
            }
        }
        
        # Top companies
        if 'company_name' in df.columns:
            stats['top_companies'] = df['company_name'].value_counts().head(10).to_dict()
        
        # Top commodities
        if 'commodity' in df.columns:
            stats['top_commodities'] = df['commodity'].value_counts().head(10).to_dict()
        
        # Top countries
        if 'country' in df.columns:
            stats['top_countries'] = df['country'].value_counts().head(10).to_dict()
        
        return stats

    def export_to_csv(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        Export DataFrame to CSV
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"mineral_news_{timestamp}.csv"
        
        try:
            df.to_csv(filename, index=False)
            return filename
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {e}")
            return None 