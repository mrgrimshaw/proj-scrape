import os
import io
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
import pandas as pd
import logging
from datetime import datetime

class GoogleDriveHandler:
    def __init__(self):
        """
        Initialize Google Drive handler
        """
        # If modifying these scopes, delete the file token.json.
        self.SCOPES = ['https://www.googleapis.com/auth/drive.file']
        self.service = None
        self.folder_id = None
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Initialize the service
        self._authenticate()

    def _authenticate(self):
        """
        Authenticate with Google Drive API
        """
        creds = None
        # The file token.json stores the user's access and refresh tokens
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                # Check if credentials.json exists
                if os.path.exists('credentials.json'):
                    flow = InstalledAppFlow.from_client_secrets_file(
                        'credentials.json', self.SCOPES)
                    creds = flow.run_local_server(port=0)
                else:
                    self.logger.warning("credentials.json not found. Google Drive upload will not be available.")
                    return
            
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('drive', 'v3', credentials=creds)
            self.logger.info("Successfully authenticated with Google Drive")
        except Exception as e:
            self.logger.error(f"Error building Google Drive service: {e}")
            self.service = None

    def create_folder(self, folder_name: str, parent_folder_id: str = None) -> str:
        """
        Create a folder in Google Drive
        """
        if not self.service:
            self.logger.error("Google Drive service not available")
            return None
        
        try:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_folder_id:
                file_metadata['parents'] = [parent_folder_id]
            
            file = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()
            
            folder_id = file.get('id')
            self.logger.info(f"Created folder '{folder_name}' with ID: {folder_id}")
            return folder_id
            
        except Exception as e:
            self.logger.error(f"Error creating folder: {e}")
            return None

    def find_folder(self, folder_name: str, parent_folder_id: str = None) -> str:
        """
        Find a folder by name in Google Drive
        """
        if not self.service:
            return None
        
        try:
            query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
            if parent_folder_id:
                query += f" and '{parent_folder_id}' in parents"
            
            results = self.service.files().list(
                q=query,
                spaces='drive',
                fields='files(id, name)'
            ).execute()
            
            files = results.get('files', [])
            if files:
                return files[0]['id']
            else:
                return None
                
        except Exception as e:
            self.logger.error(f"Error finding folder: {e}")
            return None

    def get_or_create_folder(self, folder_name: str, parent_folder_id: str = None) -> str:
        """
        Get existing folder or create new one
        """
        folder_id = self.find_folder(folder_name, parent_folder_id)
        if not folder_id:
            folder_id = self.create_folder(folder_name, parent_folder_id)
        return folder_id

    def upload_csv(self, df: pd.DataFrame, filename: str, folder_name: str = "Mineral News Monitor") -> str:
        """
        Upload DataFrame as CSV to Google Drive
        """
        if not self.service:
            self.logger.error("Google Drive service not available")
            return None
        
        try:
            # Get or create the target folder
            folder_id = self.get_or_create_folder(folder_name)
            if not folder_id:
                self.logger.error("Could not create or find target folder")
                return None
            
            # Convert DataFrame to CSV string
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_content = csv_buffer.getvalue()
            
            # Create file metadata
            file_metadata = {
                'name': filename,
                'parents': [folder_id],
                'mimeType': 'text/csv'
            }
            
            # Create media upload
            media = MediaIoBaseUpload(
                io.BytesIO(csv_content.encode('utf-8')),
                mimetype='text/csv',
                resumable=True
            )
            
            # Upload file
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, webViewLink'
            ).execute()
            
            file_id = file.get('id')
            web_link = file.get('webViewLink')
            
            self.logger.info(f"Successfully uploaded {filename} to Google Drive")
            self.logger.info(f"File ID: {file_id}")
            self.logger.info(f"Web Link: {web_link}")
            
            return file_id
            
        except Exception as e:
            self.logger.error(f"Error uploading CSV to Google Drive: {e}")
            return None

    def upload_file(self, file_path: str, folder_name: str = "Mineral News Monitor") -> str:
        """
        Upload a file to Google Drive
        """
        if not self.service:
            self.logger.error("Google Drive service not available")
            return None
        
        if not os.path.exists(file_path):
            self.logger.error(f"File not found: {file_path}")
            return None
        
        try:
            # Get or create the target folder
            folder_id = self.get_or_create_folder(folder_name)
            if not folder_id:
                self.logger.error("Could not create or find target folder")
                return None
            
            filename = os.path.basename(file_path)
            
            # Create file metadata
            file_metadata = {
                'name': filename,
                'parents': [folder_id]
            }
            
            # Create media upload
            media = MediaIoBaseUpload(
                file_path,
                resumable=True
            )
            
            # Upload file
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, webViewLink'
            ).execute()
            
            file_id = file.get('id')
            web_link = file.get('webViewLink')
            
            self.logger.info(f"Successfully uploaded {filename} to Google Drive")
            self.logger.info(f"File ID: {file_id}")
            self.logger.info(f"Web Link: {web_link}")
            
            return file_id
            
        except Exception as e:
            self.logger.error(f"Error uploading file to Google Drive: {e}")
            return None

    def list_files(self, folder_name: str = "Mineral News Monitor") -> list:
        """
        List files in a Google Drive folder
        """
        if not self.service:
            return []
        
        try:
            folder_id = self.find_folder(folder_name)
            if not folder_id:
                self.logger.warning(f"Folder '{folder_name}' not found")
                return []
            
            query = f"'{folder_id}' in parents and trashed=false"
            results = self.service.files().list(
                q=query,
                spaces='drive',
                fields='files(id, name, createdTime, modifiedTime, size)'
            ).execute()
            
            files = results.get('files', [])
            return files
            
        except Exception as e:
            self.logger.error(f"Error listing files: {e}")
            return []

    def delete_file(self, file_id: str) -> bool:
        """
        Delete a file from Google Drive
        """
        if not self.service:
            return False
        
        try:
            self.service.files().delete(fileId=file_id).execute()
            self.logger.info(f"Successfully deleted file with ID: {file_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error deleting file: {e}")
            return False

    def get_file_link(self, file_id: str) -> str:
        """
        Get the web view link for a file
        """
        if not self.service:
            return None
        
        try:
            file = self.service.files().get(
                fileId=file_id,
                fields='webViewLink'
            ).execute()
            
            return file.get('webViewLink')
            
        except Exception as e:
            self.logger.error(f"Error getting file link: {e}")
            return None

    def create_credentials_template(self):
        """
        Create a template for credentials.json
        """
        template = {
            "installed": {
                "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
                "project_id": "your-project-id",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "client_secret": "YOUR_CLIENT_SECRET",
                "redirect_uris": ["http://localhost"]
            }
        }
        
        import json
        with open('credentials_template.json', 'w') as f:
            json.dump(template, f, indent=2)
        
        self.logger.info("Created credentials_template.json. Please fill in your Google API credentials and rename to credentials.json") 