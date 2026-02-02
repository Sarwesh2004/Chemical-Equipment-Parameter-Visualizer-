"""
API Client for communicating with Django backend
"""
import requests
from typing import Optional, Dict, List, Any


class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000/api"):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.session = requests.Session()
    
    def _get_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        return headers
    
    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("headers", self._get_headers())
        return self.session.request(method, url, **kwargs)
    
    # Auth endpoints
    def login(self, username: str, password: str) -> Dict[str, Any]:
        response = self._request(
            "POST", 
            "/auth/login/",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        self.token = data.get("token")
        return data
    
    def register(self, username: str, password: str, email: str = "") -> Dict[str, Any]:
        response = self._request(
            "POST",
            "/auth/register/",
            json={"username": username, "password": password, "email": email}
        )
        response.raise_for_status()
        data = response.json()
        self.token = data.get("token")
        return data
    
    def logout(self) -> None:
        if self.token:
            try:
                self._request("POST", "/auth/logout/")
            except:
                pass
        self.token = None
    
    # Upload endpoint
    def upload_csv(self, file_path: str) -> Dict[str, Any]:
        with open(file_path, "rb") as f:
            files = {"file": (file_path.split("/")[-1].split("\\")[-1], f, "text/csv")}
            headers = {}
            if self.token:
                headers["Authorization"] = f"Token {self.token}"
            response = self.session.post(
                f"{self.base_url}/upload/",
                files=files,
                headers=headers
            )
        response.raise_for_status()
        return response.json()
    
    # Data endpoints
    def get_equipment(self, upload_id: Optional[int] = None) -> List[Dict[str, Any]]:
        params = {"upload_id": upload_id} if upload_id else {}
        response = self._request("GET", "/equipment/", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_summary(self, upload_id: Optional[int] = None) -> Dict[str, Any]:
        endpoint = f"/summary/{upload_id}/" if upload_id else "/summary/"
        response = self._request("GET", endpoint)
        response.raise_for_status()
        return response.json()
    
    def get_history(self) -> List[Dict[str, Any]]:
        response = self._request("GET", "/history/")
        response.raise_for_status()
        return response.json()
    
    def get_history_detail(self, upload_id: int) -> Dict[str, Any]:
        response = self._request("GET", f"/history/{upload_id}/")
        response.raise_for_status()
        return response.json()
    
    # Report endpoint
    def download_pdf(self, upload_id: Optional[int] = None, save_path: str = "report.pdf") -> str:
        endpoint = f"/report/pdf/{upload_id}/" if upload_id else "/report/pdf/"
        headers = {}
        if self.token:
            headers["Authorization"] = f"Token {self.token}"
        response = self.session.get(f"{self.base_url}{endpoint}", headers=headers)
        response.raise_for_status()
        
        with open(save_path, "wb") as f:
            f.write(response.content)
        return save_path


# Global API client instance
api_client = APIClient()
