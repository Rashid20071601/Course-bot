import gspread
from google.oauth2.service_account import Credentials
from typing import List, Dict, Any, Optional
import logging
import asyncio
import concurrent.futures

logger = logging.getLogger(__name__)

class GoogleSheetsService:
    def __init__(self, sheet_id: str, credentials_file: Optional[str] = None):
        self.sheet_id = sheet_id
        self.credentials_file = credentials_file
        self.client = None
        self.sheet = None
    
    async def init_service(self):
        """Initialize Google Sheets service"""
        try:
            # Run blocking operations in executor
            loop = asyncio.get_event_loop()
            
            def _init_sync():
                if self.credentials_file:
                    credentials = Credentials.from_service_account_file(
                        self.credentials_file,
                        scopes=['https://spreadsheets.google.com/feeds',
                               'https://www.googleapis.com/auth/drive']
                    )
                    client = gspread.authorize(credentials)
                else:
                    # If no credentials file, use default authentication
                    client = gspread.service_account()
                
                sheet = client.open_by_key(self.sheet_id).sheet1
                return client, sheet
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                self.client, self.sheet = await loop.run_in_executor(executor, _init_sync)
            
            logger.info("Google Sheets service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google Sheets: {e}")
            self.client = None
            self.sheet = None
    
    async def add_student_data(self, full_name: str, email: str, phone: str, 
                             course_name: str = "", timestamp: str = "") -> bool:
        """Add student data to Google Sheet"""
        try:
            if not self.sheet:
                logger.warning("Google Sheets not initialized, skipping data save")
                return False
            
            row_data = [timestamp or "N/A", full_name, email, phone, course_name]
            
            # Run blocking operation in executor
            loop = asyncio.get_event_loop()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                await loop.run_in_executor(executor, self.sheet.append_row, row_data)
            
            logger.info(f"Added student data for {email} to Google Sheets")
            return True
        except Exception as e:
            logger.error(f"Failed to add data to Google Sheets: {e}")
            return False
    
    async def get_all_students(self) -> List[Dict[str, Any]]:
        """Get all students from the sheet"""
        try:
            if not self.sheet:
                return []
            
            # Run blocking operation in executor
            loop = asyncio.get_event_loop()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                records = await loop.run_in_executor(executor, self.sheet.get_all_records)
            
            return records
        except Exception as e:
            logger.error(f"Failed to get students from Google Sheets: {e}")
            return []
    
    async def search_by_email(self, email: str) -> List[Dict[str, Any]]:
        """Search for students by email"""
        try:
            students = await self.get_all_students()
            return [s for s in students if email.lower() in s.get('Email', '').lower()]
        except Exception as e:
            logger.error(f"Failed to search by email: {e}")
            return []