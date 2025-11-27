"""UCI Machine Learning Repository client for dataset search and download."""

import os
import re
from typing import Dict, List, Optional
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup


class UCIClient:
    """Client for interacting with UCI Machine Learning Repository."""

    BASE_URL = "https://archive.ics.uci.edu/ml/"
    DATASETS_URL = "https://archive.ics.uci.edu/ml/datasets.php"

    def __init__(self) -> None:
        """Initialize UCI client."""
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        
        # Cache for dataset list
        self._dataset_cache: Optional[List[Dict]] = None

    async def _fetch_dataset_list(self) -> List[Dict]:
        """
        Fetch and parse the list of datasets from UCI.

        Returns:
            List[Dict]: List of dataset metadata
        """
        if self._dataset_cache:
            return self._dataset_cache

        try:
            response = self.session.get(self.DATASETS_URL, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find dataset table
            datasets = []
            table = soup.find('table')
            
            if table:
                rows = table.find_all('tr')[1:]  # Skip header
                
                for row in rows:
                    cols = row.find_all('td')
                    if len(cols) >= 4:
                        name_link = cols[0].find('a')
                        if name_link:
                            dataset = {
                                "name": name_link.text.strip(),
                                "title": name_link.text.strip(),
                                "source": "uci",
                                "uri": urljoin(self.BASE_URL, name_link.get('href', '')),
                                "data_types": cols[1].text.strip() if len(cols) > 1 else "",
                                "task": cols[2].text.strip() if len(cols) > 2 else "",
                                "n_instances": self._parse_number(cols[3].text) if len(cols) > 3 else 0,
                                "n_features": self._parse_number(cols[4].text) if len(cols) > 4 else 0,
                                "year": cols[5].text.strip() if len(cols) > 5 else "",
                            }
                            datasets.append(dataset)
            
            self._dataset_cache = datasets
            return datasets

        except Exception as e:
            print(f"Failed to fetch UCI dataset list: {e}")
            return []

    def _parse_number(self, text: str) -> int:
        """Parse number from text, handling various formats."""
        try:
            # Remove non-numeric characters except digits
            num_str = re.sub(r'[^\d]', '', text)
            return int(num_str) if num_str else 0
        except:
            return 0

    async def search(self, keywords: List[str], max_results: int = 10) -> List[Dict]:
        """
        Search for datasets in UCI repository.

        Args:
            keywords: List of search keywords
            max_results: Maximum number of results

        Returns:
            List[Dict]: List of dataset metadata
        """
        try:
            # Fetch all datasets
            all_datasets = await self._fetch_dataset_list()
            
            # Filter by keywords
            keyword_lower = [k.lower() for k in keywords]
            filtered = []
            
            for dataset in all_datasets:
                dataset_text = f"{dataset['name']} {dataset.get('task', '')}".lower()
                
                # Check if any keyword matches
                if any(keyword in dataset_text for keyword in keyword_lower):
                    filtered.append(dataset)
                
                if len(filtered) >= max_results:
                    break
            
            return filtered

        except Exception as e:
            print(f"UCI search failed: {e}")
            return []

    async def download(self, dataset_uri: str, destination: str) -> Optional[str]:
        """
        Download a UCI dataset.

        Args:
            dataset_uri: Dataset URI
            destination: Destination directory

        Returns:
            Optional[str]: Path to downloaded file
        """
        try:
            # Create destination directory
            os.makedirs(destination, exist_ok=True)
            
            # Fetch dataset page
            response = self.session.get(dataset_uri, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find data folder link
            data_link = None
            for link in soup.find_all('a'):
                href = link.get('href', '')
                if 'data' in href.lower() or '.data' in href.lower():
                    data_link = urljoin(dataset_uri, href)
                    break
            
            if not data_link:
                print("Could not find data link on UCI page")
                return None
            
            # Download data file
            data_response = self.session.get(data_link, timeout=30)
            data_response.raise_for_status()
            
            # Save to file
            filename = os.path.basename(data_link) or "data.csv"
            output_path = os.path.join(destination, filename)
            
            with open(output_path, 'wb') as f:
                f.write(data_response.content)
            
            return output_path

        except Exception as e:
            print(f"UCI download failed: {e}")
            return None

    async def get_metadata(self, dataset_name: str) -> Optional[Dict]:
        """
        Get metadata for a specific dataset.

        Args:
            dataset_name: Dataset name

        Returns:
            Optional[Dict]: Dataset metadata
        """
        try:
            all_datasets = await self._fetch_dataset_list()
            
            for dataset in all_datasets:
                if dataset['name'].lower() == dataset_name.lower():
                    return dataset
            
            return None

        except Exception as e:
            print(f"Failed to get UCI metadata: {e}")
            return None

    async def search_by_task(self, task_type: str, max_results: int = 10) -> List[Dict]:
        """
        Search datasets by ML task type.

        Args:
            task_type: ML task type
            max_results: Maximum number of results

        Returns:
            List[Dict]: List of dataset metadata
        """
        try:
            all_datasets = await self._fetch_dataset_list()
            
            # Map task types
            task_mapping = {
                "classification": "classification",
                "regression": "regression",
                "clustering": "clustering",
                "nlp": "text",
            }
            
            search_task = task_mapping.get(task_type.lower(), task_type.lower())
            
            # Filter by task
            filtered = [
                dataset for dataset in all_datasets
                if search_task in dataset.get('task', '').lower()
            ]
            
            return filtered[:max_results]

        except Exception as e:
            print(f"UCI task search failed: {e}")
            return []
