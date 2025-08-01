import spacy
import re
from typing import Dict, List, Tuple
import logging
from collections import defaultdict

class EntityExtractor:
    def __init__(self):
        """
        Initialize the entity extractor with spaCy model
        """
        try:
            # Try to load English model, download if not available
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # If model not available, download it
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        # Mining-specific entity patterns
        self.mining_patterns = {
            'company_suffixes': [
                'Ltd', 'Limited', 'Inc', 'Incorporated', 'Corp', 'Corporation',
                'LLC', 'PLC', 'AG', 'SA', 'NV', 'AB', 'ASX', 'TSX', 'TSXV',
                'OTC', 'NYSE', 'NASDAQ', 'JSE', 'LSE', 'AIM'
            ],
            'project_indicators': [
                'project', 'mine', 'deposit', 'prospect', 'tenement', 'license',
                'permit', 'concession', 'block', 'area', 'zone', 'district',
                'field', 'basin', 'belt', 'province', 'region'
            ],
            'commodity_patterns': {
                'gold': r'\b(gold|Au|ounce|oz|g/t|gpt)\b',
                'silver': r'\b(silver|Ag|ounce|oz|g/t|gpt)\b',
                'copper': r'\b(copper|Cu|copper equivalent|CuEq|%)\b',
                'lithium': r'\b(lithium|Li|lithium carbonate|Li2CO3|spodumene|Li2O)\b',
                'nickel': r'\b(nickel|Ni|nickel equivalent|NiEq)\b',
                'zinc': r'\b(zinc|Zn|%)\b',
                'lead': r'\b(lead|Pb|%)\b',
                'iron': r'\b(iron|Fe|iron ore|hematite|magnetite|%)\b',
                'coal': r'\b(coal|thermal coal|coking coal|metallurgical coal)\b',
                'uranium': r'\b(uranium|U|U3O8|pound|lb)\b'
            },
            'resource_standards': [
                'JORC', '43-101', 'NI 43-101', 'SAMREC', 'CIM', 'CIM Definition Standards',
                'Australasian Code for Reporting of Exploration Results', 'Canadian Institute of Mining'
            ],
            'management_titles': [
                'CEO', 'Chief Executive Officer', 'President', 'Managing Director',
                'Executive Chairman', 'Chairman', 'Director', 'CFO', 'Chief Financial Officer',
                'COO', 'Chief Operating Officer', 'VP', 'Vice President', 'General Manager',
                'Exploration Manager', 'Technical Director', 'Geologist', 'Senior Geologist'
            ]
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract entities from text using spaCy and custom patterns
        """
        if not text or len(text.strip()) < 50:
            return {}
        
        entities = {
            'companies': [],
            'projects': [],
            'locations': [],
            'commodities': [],
            'management': [],
            'resource_standards': [],
            'dates': [],
            'measurements': []
        }
        
        try:
            # Process text with spaCy
            doc = self.nlp(text)
            
            # Extract entities using spaCy
            entities.update(self._extract_spacy_entities(doc))
            
            # Extract entities using custom patterns
            entities.update(self._extract_custom_entities(text))
            
            # Extract measurements and grades
            entities['measurements'] = self._extract_measurements(text)
            
            # Clean and deduplicate entities
            entities = self._clean_entities(entities)
            
        except Exception as e:
            self.logger.error(f"Error extracting entities: {e}")
        
        return entities

    def _extract_spacy_entities(self, doc) -> Dict[str, List[str]]:
        """
        Extract entities using spaCy's built-in NER
        """
        entities = {
            'companies': [],
            'locations': [],
            'dates': []
        }
        
        for ent in doc.ents:
            if ent.label_ == 'ORG':
                # Filter for mining companies
                if self._is_mining_company(ent.text):
                    entities['companies'].append(ent.text.strip())
            elif ent.label_ == 'GPE' or ent.label_ == 'LOC':
                entities['locations'].append(ent.text.strip())
            elif ent.label_ == 'DATE':
                entities['dates'].append(ent.text.strip())
        
        return entities

    def _extract_custom_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract entities using custom patterns
        """
        entities = {
            'companies': [],
            'projects': [],
            'commodities': [],
            'management': [],
            'resource_standards': []
        }
        
        # Extract companies using patterns
        entities['companies'].extend(self._extract_companies(text))
        
        # Extract projects
        entities['projects'].extend(self._extract_projects(text))
        
        # Extract commodities
        entities['commodities'].extend(self._extract_commodities(text))
        
        # Extract management
        entities['management'].extend(self._extract_management(text))
        
        # Extract resource standards
        entities['resource_standards'].extend(self._extract_resource_standards(text))
        
        return entities

    def _extract_companies(self, text: str) -> List[str]:
        """
        Extract company names using patterns
        """
        companies = []
        
        # Look for company patterns with suffixes
        for suffix in self.mining_patterns['company_suffixes']:
            pattern = rf'\b([A-Z][a-zA-Z\s&]+)\s+{suffix}\b'
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                company_name = match.group(1).strip()
                if len(company_name) > 2 and self._is_valid_company(company_name):
                    companies.append(f"{company_name} {suffix}")
        
        # Look for ASX/TSX ticker patterns
        ticker_pattern = r'\b([A-Z]{3,4})\.(ASX|TSX|TSXV|OTC|NYSE|NASDAQ)\b'
        matches = re.finditer(ticker_pattern, text)
        for match in matches:
            ticker = match.group(1)
            exchange = match.group(2)
            companies.append(f"{ticker}.{exchange}")
        
        return companies

    def _extract_projects(self, text: str) -> List[str]:
        """
        Extract project names
        """
        projects = []
        
        # Look for project patterns
        for indicator in self.mining_patterns['project_indicators']:
            pattern = rf'\b([A-Z][a-zA-Z\s]+)\s+{indicator}\b'
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                project_name = match.group(1).strip()
                if len(project_name) > 2:
                    projects.append(f"{project_name} {indicator}")
        
        # Look for quoted project names
        quoted_pattern = r'"([^"]+)"'
        matches = re.finditer(quoted_pattern, text)
        for match in matches:
            quoted_text = match.group(1)
            if any(indicator.lower() in quoted_text.lower() for indicator in self.mining_patterns['project_indicators']):
                projects.append(quoted_text)
        
        return projects

    def _extract_commodities(self, text: str) -> List[str]:
        """
        Extract commodity mentions
        """
        commodities = []
        
        for commodity, pattern in self.mining_patterns['commodity_patterns'].items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                commodities.append(match.group(1))
        
        return commodities

    def _extract_management(self, text: str) -> List[str]:
        """
        Extract management titles and names
        """
        management = []
        
        for title in self.mining_patterns['management_titles']:
            pattern = rf'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\s+{title}\b'
            matches = re.finditer(pattern, text)
            for match in matches:
                name = match.group(1)
                management.append(f"{name} {title}")
        
        return management

    def _extract_resource_standards(self, text: str) -> List[str]:
        """
        Extract resource standard mentions
        """
        standards = []
        
        for standard in self.mining_patterns['resource_standards']:
            if standard.lower() in text.lower():
                standards.append(standard)
        
        return standards

    def _extract_measurements(self, text: str) -> List[str]:
        """
        Extract measurements and grades
        """
        measurements = []
        
        # Grade patterns
        grade_patterns = [
            r'\b(\d+\.?\d*)\s*(g/t|gpt|ppm|%)\b',  # Gold grades
            r'\b(\d+\.?\d*)\s*(m|metres|meters)\b',  # Intercepts
            r'\b(\d+\.?\d*)\s*(oz|ounce|ounces)\b',  # Ounces
            r'\b(\d+\.?\d*)\s*(t|tonnes|tons)\b',   # Tonnes
        ]
        
        for pattern in grade_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                measurements.append(match.group(0))
        
        return measurements

    def _is_mining_company(self, text: str) -> bool:
        """
        Check if a company name is likely a mining company
        """
        mining_keywords = [
            'mining', 'mineral', 'resource', 'exploration', 'gold', 'copper',
            'lithium', 'nickel', 'zinc', 'lead', 'iron', 'coal', 'uranium',
            'metals', 'ore', 'mine', 'drill', 'assay'
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in mining_keywords)

    def _is_valid_company(self, name: str) -> bool:
        """
        Validate if a company name is reasonable
        """
        # Filter out common words that aren't company names
        invalid_words = [
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of',
            'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
            'before', 'after', 'above', 'below', 'between', 'among'
        ]
        
        words = name.split()
        if len(words) < 1:
            return False
        
        # Check if it's not just common words
        if all(word.lower() in invalid_words for word in words):
            return False
        
        return True

    def _clean_entities(self, entities: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """
        Clean and deduplicate extracted entities
        """
        cleaned = {}
        
        for entity_type, entity_list in entities.items():
            # Remove duplicates while preserving order
            seen = set()
            cleaned_list = []
            
            for entity in entity_list:
                entity_clean = entity.strip()
                if entity_clean and entity_clean not in seen:
                    seen.add(entity_clean)
                    cleaned_list.append(entity_clean)
            
            cleaned[entity_type] = cleaned_list
        
        return cleaned

    def extract_project_context(self, text: str, project_name: str) -> Dict[str, List[str]]:
        """
        Extract context-specific entities for a project
        """
        context_entities = {
            'local_communities': [],
            'environmental_issues': [],
            'regulatory_bodies': [],
            'infrastructure': [],
            'geological_features': []
        }
        
        # Look for community mentions near project name
        if project_name in text:
            # Find sentences containing project name
            sentences = text.split('.')
            for sentence in sentences:
                if project_name in sentence:
                    # Extract potential community names
                    doc = self.nlp(sentence)
                    for ent in doc.ents:
                        if ent.label_ == 'GPE' and ent.text != project_name:
                            context_entities['local_communities'].append(ent.text)
        
        return context_entities 