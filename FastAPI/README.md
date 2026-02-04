# 🌱 Smart Farming Advisory System - THANGAVEL

A comprehensive system for **reducing fertilizer and pesticide usage** using Soil Health Card, Leaf Colour Chart (LCC), and Weather API integration.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [System Architecture](#system-architecture)
- [Installation](#installation)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Data Models](#data-models)
- [Testing](#testing)
- [Contributing](#contributing)
- [License](#license)

---

## 🌾 Overview

The **Smart Farming Advisory System** is designed to help farmers optimize their input usage by integrating three key agricultural technologies:

1. **Soil Health Card (SHC)** - Analyzes soil nutrients and provides fertilizer recommendations
2. **Leaf Colour Chart (LCC)** - Uses color readings to determine nitrogen status and optimize N application
3. **Weather API** - Real-time weather data for optimal timing of farm operations

### Benefits

- 🧪 **Reduce fertilizer usage by 15-30%**
- 🐛 **Reduce pesticide usage by 20-40%**
- 🌍 **Improve soil health**
- 💰 **Increase crop yields**
- ♻️ **Protect the environment**

---

## ✨ Features

### 1. Soil Health Card Analysis

- **Nutrient Analysis**: N, P, K, and micronutrients (Zn, Fe, Mn, Cu, B, S)
- **pH Assessment**: Categorizes soil acidity/alkalinity
- **Organic Carbon**: Evaluates soil organic matter
- **Health Score**: Calculates overall soil health score (0-100)
- **Recommendations**: Provides specific fertilizer recommendations

### 2. Leaf Colour Chart (LCC) Analysis

- **Nitrogen Status**: Determines N deficiency based on leaf color
- **Chlorophyll Estimation**: Estimates chlorophyll content
- **Optimal N Application**: Calculates recommended N application
- **Savings Potential**: Estimates potential nitrogen savings

### 3. Weather Integration

- **Current Weather**: Real-time temperature, humidity, rainfall, wind
- **Spraying Suitability**: Determines optimal spraying conditions
- **Irrigation Recommendations**: Assesses irrigation needs
- **Disease Risk**: Evaluates disease risk based on weather
- **Pest Risk**: Assesses pest activity risk

### 4. Integrated Recommendations

- **Fertilizer Optimization**: Urea, DAP, MOP, micronutrients
- **Pesticide Reduction**: Insecticide, fungicide, herbicide optimization
- **IPM Strategies**: Integrated Pest Management alternatives
- **Action Items**: Immediate and seasonal actions

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Smart Farming Advisory                    │
│                       THANGAVEL                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │    Soil      │  │     Leaf     │  │    Weather   │       │
│  │   Health     │  │   Colour     │  │     API      │       │
│  │    Card      │  │    Chart     │  │              │       │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘       │
│         │                 │                 │                │
│         └────────────────┼─────────────────┘                │
│                          ▼                                  │
│              ┌──────────────────────┐                       │
│              │   Recommendation     │                       │
│              │       Engine         │                       │
│              └──────────┬───────────┘                       │
│                         ▼                                   │
│              ┌──────────────────────┐                       │
│              │   REST API           │                       │
│              │   (FastAPI)          │                       │
│              └──────────────────────┘                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

1. **Clone the repository**
   ```bash
   cd FastAPI
   ```

2. **Create virtual environment** (optional but recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   .\venv\Scripts\activate   # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (optional)
   ```bash
   # Create .env file
   echo "OPENWEATHER_API_KEY=your_api_key" > .env
   ```

   Get your free API key from: https://openweathermap.org/api

---

## 🚀 Usage

### Running the Server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Quick Example

```python
import requests

# Complete advisory request
data = {
    "latitude": 11.0168,
    "longitude": 76.9558,
    "location_name": "Coimbatore, Tamil Nadu",
    "crop_type": "paddy",
    "farm_size_hectares": 2.5,
    "soil_data": {
        "soil_type": "clay",
        "ph_level": 6.5,
        "organic_carbon": 0.6,
        "nitrogen": 250,
        "phosphorus": 30,
        "potassium": 200,
        "zinc": 0.8,
        "iron": 5.0
    },
    "leaf_data": {
        "crop_type": "paddy",
        "leaf_colour_value": 3,
        "growth_stage": "tillering",
        "days_after_sowing": 45
    }
}

response = requests.post(
    "http://localhost:8000/api/v1/advisory/complete",
    json=data
)

result = response.json()
print(result["advisory"]["total_fertilizer_savings_percent"])
print(result["advisory"]["total_pesticide_savings_percent"])
```

---

## 📡 API Endpoints

### Base Information

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API status and endpoints |
| GET | `/health` | Health check |
| GET | `/api/v1/crops` | List supported crops |

### Soil Analysis

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/soil/analyze` | Analyze Soil Health Card |

### Leaf Analysis

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/leaf/analyze` | Analyze Leaf Colour Chart |

### Weather Analysis

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/weather/analyze` | Analyze weather conditions |

### Complete Advisory

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/advisory/complete` | Get complete farming advisory |
| GET | `/api/v1/recommendations/summary` | Quick recommendations summary |

---

## 📊 Data Models

### Soil Health Card

```python
{
    "soil_type": "loamy",
    "ph_level": 7.0,
    "organic_carbon": 0.8,  # %
    "nitrogen": 300,         # kg/ha
    "phosphorus": 35,        # kg/ha
    "potassium": 250,        # kg/ha
    "zinc": 1.0,             # ppm
    "iron": 6.0,             # ppm
    # ... other micronutrients
}
```

### Leaf Colour Chart

```python
{
    "crop_type": "paddy",
    "leaf_colour_value": 3,     # 1-5 scale
    "growth_stage": "tillering",
    "days_after_sowing": 45
}
```

### Weather Data

```python
{
    "latitude": 11.0168,
    "longitude": 76.9558
}
```

### Response

```python
{
    "status": "success",
    "advisory": {
        "total_fertilizer_savings_percent": 22.5,
        "total_pesticide_savings_percent": 18.0,
        "environmental_impact_score": 85.5,
        "fertilizer_recommendations": [...],
        "pesticide_recommendations": [...],
        "immediate_actions": [...],
        "seasonal_actions": [...]
    }
}
```

---

## 🧪 Testing

### Run Tests

```bash
pytest FastAPI/tests/ -v
```

### Test Coverage

- Soil analysis service tests
- Leaf colour chart service tests
- Weather service tests
- Recommendation engine tests
- API endpoint tests

---

## 🛠️ Technologies Used

- **FastAPI** - Modern Python web framework
- **Pydantic** - Data validation
- **httpx** - Async HTTP client
- **Python-dotenv** - Environment variable management
- **pytest** - Testing framework

---

## 📝 API Key Setup

For production use, get a free API key from [OpenWeatherMap](https://openweathermap.org/api):

1. Sign up at https://openweathermap.org/
2. Go to https://home.openweathermap.org/api_keys
3. Create an API key
4. Set it in your environment:
   ```bash
   export OPENWEATHER_API_KEY=your_api_key
   ```

> **Note**: If no API key is provided, the system will use mock weather data for testing.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍🌾 Author

**THANGAVEL**

A Smart Farming Advisory System designed to help farmers reduce input costs and protect the environment through data-driven recommendations.

---

## 🙏 Acknowledgments

- Indian Council of Agricultural Research (ICAR) for Soil Health Card guidelines
- International Rice Research Institute (IRRI) for Leaf Colour Chart methodology
- OpenWeatherMap for weather data API
