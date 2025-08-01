#!/usr/bin/env python3
\"\"\"
Test setup for Mineral News Monitor
\"\"\"

import sys
import importlib

def test_imports():
    \"\"\"Test if all required packages can be imported\"\"\"
    print('Testing package imports...')
    
    required_packages = [
        'streamlit',
        'requests',
        'beautifulsoup4',
        'feedparser',
        'trafilatura',
        'newspaper3k',
        'spacy',
        'pandas',
        'numpy',
        'google.api_core',
        'google.auth',
        'googleapiclient'
    ]
    
    failed_imports = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f' {package}')
        except ImportError as e:
            print(f' {package}: {e}')
            failed_imports.append(package)
    
    return len(failed_imports) == 0

def test_spacy_model():
    \"\"\"Test if spaCy English model is available\"\"\"
    print('\\nTesting spaCy English model...')
    
    try:
        import spacy
        nlp = spacy.load('en_core_web_sm')
        print(' spaCy English model loaded successfully')
        
        # Test basic functionality
        doc = nlp('BHP Group Limited announced new drilling results at their copper project in Chile.')
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        print(f' Entity extraction test: {entities}')
        
        return True
    except OSError as e:
        print(f' spaCy model not found: {e}')
        print('Run: python -m spacy download en_core_web_sm')
        return False
    except Exception as e:
        print(f' spaCy error: {e}')
        return False

def test_modules():
    \"\"\"Test if custom modules can be imported\"\"\"
    print('\\nTesting custom modules...')
    
    try:
        from modules.news_scraper import NewsScraper
        print(' NewsScraper imported')
        
        from modules.entity_extractor import EntityExtractor
        print(' EntityExtractor imported')
        
        from modules.data_processor import DataProcessor
        print(' DataProcessor imported')
        
        from modules.google_drive_handler import GoogleDriveHandler
        print(' GoogleDriveHandler imported')
        
        return True
    except ImportError as e:
        print(f' Module import error: {e}')
        return False

def test_basic_functionality():
    \"\"\"Test basic functionality of key components\"\"\"
    print('\\nTesting basic functionality...')
    
    try:
        # Test EntityExtractor
        from modules.entity_extractor import EntityExtractor
        extractor = EntityExtractor()
        
        test_text = 'BHP Group Limited announced new drilling results at their copper project in Chile. CEO Mike Henry stated the results exceeded expectations.'
        entities = extractor.extract_entities(test_text)
        
        print(f' Entity extraction test completed')
        print(f'  Found entities: {list(entities.keys())}')
        
        # Test DataProcessor
        from modules.data_processor import DataProcessor
        processor = DataProcessor()
        print(' DataProcessor initialized')
        
        return True
    except Exception as e:
        print(f' Functionality test failed: {e}')
        return False

def main():
    \"\"\"Run all tests\"\"\"
    print('Mineral News Monitor - Setup Test')
    print('=' * 40)
    
    all_tests_passed = True
    
    # Test imports
    if not test_imports():
        all_tests_passed = False
    
    # Test spaCy model
    if not test_spacy_model():
        all_tests_passed = False
    
    # Test modules
    if not test_modules():
        all_tests_passed = False
    
    # Test basic functionality
    if not test_basic_functionality():
        all_tests_passed = False
    
    print('\\n' + '=' * 40)
    if all_tests_passed:
        print(' All tests passed! Setup is complete.')
        print('\\nYou can now run the application with:')
        print('streamlit run app.py')
    else:
        print(' Some tests failed. Please check the errors above.')
        print('\\nCommon fixes:')
        print('1. Install missing packages: pip install -r requirements.txt')
        print('2. Install spaCy model: python -m spacy download en_core_web_sm')
        print('3. Check that all module files are present in the modules/ directory')
    
    return all_tests_passed

if __name__ == '__main__':
    success = main()
    if not success:
        sys.exit(1)
