#!/usr/bin/env python3
\"\"\"
Setup script for Mineral News Monitor
\"\"\"

import subprocess
import sys
import os

def run_command(command, description):
    \"\"\"Run a command and return success status\"\"\"
    print(f'{description}...')
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f' {description} completed successfully')
        return True
    except subprocess.CalledProcessError as e:
        print(f' {description} failed: {e}')
        if e.stdout:
            print(f'stdout: {e.stdout}')
        if e.stderr:
            print(f'stderr: {e.stderr}')
        return False

def main():
    print('Mineral News Monitor - Setup')
    print('=' * 40)
    
    print(f'Python version: {sys.version}')
    
    # Install requirements
    if not run_command('pip install -r requirements.txt', 'Installing Python requirements'):
        print('\\nFailed to install requirements. Please check your Python installation.')
        return False
    
    # Install spaCy model
    if not run_command('python -m spacy download en_core_web_sm', 'Installing spaCy English model'):
        print('\\nFailed to install spaCy model. You can try manually:')
        print('python -m spacy download en_core_web_sm')
    
    # Run tests
    print('\\nTesting setup...')
    if not run_command('python test_setup.py', 'Running setup tests'):
        print('\\nSetup tests failed. Please check the errors above.')
        return False
    
    print('\\n' + '=' * 40)
    print(' Setup completed successfully!')
    print('\\nTo run the application:')
    print('1. Double-click run_app.bat (Windows)')
    print('2. Or run: streamlit run app.py')
    print('\\nFor Google Drive integration:')
    print('1. Create a Google Cloud project')
    print('2. Enable Google Drive API')
    print('3. Create OAuth 2.0 credentials')
    print('4. Download as credentials.json')
    print('5. Place credentials.json in this directory')
    
    return True

if __name__ == '__main__':
    success = main()
    if not success:
        sys.exit(1)
