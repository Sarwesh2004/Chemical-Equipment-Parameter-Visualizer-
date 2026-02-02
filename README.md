# Chemical Equipment Parameter Visualizer

A hybrid **Web + Desktop** application for visualizing and analyzing chemical equipment parameters from CSV files.

![Tech Stack](https://img.shields.io/badge/Django-4.2+-green?logo=django)
![React](https://img.shields.io/badge/React-18.2+-blue?logo=react)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-purple)

## 🚀 Features

- **CSV Upload** - Upload equipment data via drag-drop (web) or file browser (desktop)
- **Data Visualization** - Interactive charts using Chart.js (web) and Matplotlib (desktop)
- **Summary Statistics** - Total count, averages for flowrate, pressure, temperature
- **Equipment Type Distribution** - Pie chart breakdown of equipment categories
- **Upload History** - Stores last 5 uploaded datasets
- **PDF Reports** - Generate downloadable PDF reports
- **Authentication** - Basic user registration and login

## 📁 Project Structure

```
foseeintern/
├── backend/                 # Django REST API
│   ├── chemical_api/        # Django settings
│   ├── equipment/           # Main app (models, views, APIs)
│   └── requirements.txt
├── frontend/                # React Web App
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API client
│   │   └── App.jsx
│   └── package.json
├── desktop/                 # PyQt5 Desktop App
│   ├── app/
│   │   ├── main_window.py   # Main application window
│   │   ├── chart_widget.py  # Matplotlib charts
│   │   └── api_client.py    # Backend API client
│   └── main.py
└── sample_equipment_data.csv
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- pip

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Backend runs at: http://127.0.0.1:8000

### 2. React Frontend Setup

```bash
cd frontend
npm install
npm run dev
```
Frontend runs at: http://localhost:3000

### 3. Desktop App Setup

```bash
cd desktop
pip install -r requirements.txt
python main.py
```

## 📊 Sample Data

Use the provided `sample_equipment_data.csv` for testing:

| Equipment Name | Type | Flowrate | Pressure | Temperature |
|---------------|------|----------|----------|-------------|
| Pump-1 | Pump | 120 | 5.2 | 110 |
| Compressor-1 | Compressor | 95 | 8.4 | 95 |
| Valve-1 | Valve | 60 | 4.1 | 105 |
| ... | ... | ... | ... | ... |

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/login/` | POST | User login |
| `/api/auth/register/` | POST | User registration |
| `/api/upload/` | POST | Upload CSV file |
| `/api/summary/` | GET | Get summary statistics |
| `/api/equipment/` | GET | Get equipment data |
| `/api/history/` | GET | Get upload history |
| `/api/report/pdf/` | GET | Download PDF report |

## 🎨 Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django + Django REST Framework |
| Database | SQLite |
| Web Frontend | React.js + Chart.js + Vite |
| Desktop Frontend | PyQt5 + Matplotlib |
| Data Processing | Pandas |
| PDF Generation | ReportLab |

## 📸 Screenshots

### Web Application
- Modern dark theme with glassmorphism
- Drag-and-drop file upload
- Interactive Chart.js visualizations
- Responsive design

### Desktop Application
- Native PyQt5 interface
- Matplotlib chart tabs
- File browser integration
- Dark theme styling

## 📝 License

MIT License - Feel free to use this project for learning and development.
