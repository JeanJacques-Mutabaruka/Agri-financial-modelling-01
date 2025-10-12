# 🌾 Agribusiness Financial Modeling System

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://findap-agri-fin-model.streamlit.app/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An advanced financial modeling platform designed specifically for agricultural businesses in Africa and developing countries. This tool provides comprehensive financial planning, cashflow projections, and financing structure analysis tailored to the unique characteristics of smallholder agriculture.

## 🎯 Project Overview

The Agricultural Financial Modeling System addresses critical gaps in traditional financial models by accounting for:

- **Multi-product portfolios** with different production schedules
- **High price volatility** for both inputs and outputs
- **Seasonal variations** in resource consumption and production
- **Multiple production modes** (mechanized/non-mechanized, irrigated/rain-fed)
- **Monthly cashflow projections** over 5-10 year horizons

## ✨ Key Features

### 1. **Project Identification & Planning**
- Comprehensive farmer/project information management
- Customizable production planning interface
- Multi-scenario analysis (yield, irrigation, pricing, mechanization)

### 2. **Advanced Product Management**
- Support for multiple crops and livestock products
- Flexible production scheduling across different periods
- Customizable crop database with upload/download capabilities
- Production mode combinations (irrigation × mechanization scenarios)

### 3. **Direct Inputs Management**
- Detailed tracking of production inputs (seeds, fertilizers, fuel, labor, etc.)
- Monthly quantity and price variations
- 10-year projection factors for quantities and prices
- Scenario-specific input requirements

### 4. **Operating Expenses (OPEX)**
- Comprehensive indirect cost tracking
- Monthly breakdown of operational expenses
- Multi-year expense projections with growth factors
- Category-based expense organization

### 5. **Financing Structure Analysis**
- Multi-source financing (equity, grants, debt, other)
- Period-based financing requirements calculation
- Automatic loan amount computation
- Integrated financing summary tables

### 6. **Financial Statements & Reports**
- Monthly cashflow projections
- Income statements
- Balance sheets
- Key financial aggregates dashboard
- Export capabilities for further analysis

## 🚀 Live Demo

Access the application here: **[https://findap-agri-fin-model.streamlit.app/](https://findap-agri-fin-model.streamlit.app/)**

## 📋 Requirements

```
streamlit>=1.28.0
pandas>=2.0.0
openpyxl>=3.1.0
python-dateutil>=2.8.0
```

## 🛠️ Installation

### Option 1: Clone and Run Locally

```bash
# Clone the repository
git clone https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01.git

# Navigate to project directory
cd Agri-financial-modelling-01

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run main_controller.py
```

### Option 2: Use the Online Version

Simply visit [https://findap-agri-fin-model.streamlit.app/](https://findap-agri-fin-model.streamlit.app/) to use the application without any installation.

## 📁 Project Structure

```
Agri-financial-modelling-01/
│
├── findap_streamlit/
│   └── agri_financial_model/
│       ├── components/           # UI components
│       │   ├── dashboard.py      # Main dashboard
│       │   ├── crop_selection.py # Crop database management
│       │   ├── crop_direct_inputs.py  # Direct inputs management
│       │   ├── operating_expenses.py  # OPEX management
│       │   ├── assets.py         # Asset management
│       │   ├── assumptions.py    # Financial assumptions
│       │   └── financial_statements.py # Reports generation
│       │
│       ├── models/               # Data models
│       │   └── constants.py      # Default databases & constants
│       │
│       └── utils/                # Utility functions
│           ├── data_handler.py   # Data I/O operations
│           └── calculations.py   # Financial calculations
│
├── main_controller.py            # Application entry point
└── README.md                     # This file
```

## 💡 Usage Guide

### Step 1: Project Identification
1. Navigate to the **Dashboard** tab
2. Enter farmer/project information (name, location, contact details)
3. This information will be used across all reports

### Step 2: Production Planning
1. Add products/crops to your production mix
2. Specify farm size (hectares or livestock units)
3. Set production start date and duration
4. Select production scenarios:
   - Yield scenario (Low/Mid/High)
   - Irrigation status (Irrigated/Not irrigated)
   - Price scenario (Low/Mid/High)
   - Mechanization level (Not mechanized/IoT/Fully mechanized)

### Step 3: Configure Direct Inputs
1. Go to **Crop Direct Inputs** tab
2. Add or upload input data (seeds, fertilizers, labor, etc.)
3. Set monthly quantities and prices
4. Define quantity and price factors for 10-year projections
5. Review cost summaries

### Step 4: Set Operating Expenses
1. Navigate to **Operating Expenses** tab
2. Add indirect costs (utilities, rent, administrative expenses, etc.)
3. Set monthly distributions and yearly factors
4. Review OPEX summary

### Step 5: Define Financing Structure
1. Return to **Dashboard** tab
2. Expand the Financing Structure section
3. Input equity contributions, grants, and other financing sources
4. Review calculated loan requirements

### Step 6: Generate Financial Statements
1. Go to **Financial Statements** tab
2. Click "Calculate Model" to generate projections
3. Review monthly cashflows, income statements, and balance sheets
4. Export results for further analysis

## 🎯 Target Audience

This tool is designed for:

- **Financial Institutions (Microfinance, commercial/development Banks, insurance companies, etc)**: Assess agricultural loan applications and structure appropriate financial products
- **Agricultural Cooperatives**: Plan financing needs and optimize production schedules
- **Development Organizations & Donors**: Evaluate project viability and design support programs
- **Farmers & Agribusiness Entrepreneurs**: Create detailed business plans and financial projections
- **Agricultural Consultants & Researchers**: Analyze agricultural business models and conduct feasibility studies

## 🌍 Regional Focus

While designed with African and developing country contexts in mind, the tool is applicable globally. It specifically addresses:

- **Smallholder agriculture** characteristics
- **High seasonality** in production and cashflows
- **Limited mechanization** options
- **Climate variability** impacts (irrigation scenarios)
- **Market price volatility**
- **Limited access to finance**

## 📊 Technical Highlights

### Data Management
- **Upload/Download**: Excel-based data import/export for all components
- **Data Validation**: Built-in validation for uploaded files
- **Session Management**: Persistent data across tabs during user session

### Calculation Engine
- **Scenario Analysis**: Automatic calculations across multiple scenarios
- **Monthly Granularity**: Precise monthly cashflow projections
- **Multi-year Projections**: 5-10 year financial forecasts
- **Factor-based Growth**: Quantity and price evolution over time

### User Interface
- **Intuitive Design**: Color-coded sections for easy navigation
- **Interactive Tables**: Editable data grids with real-time updates
- **Responsive Layout**: Works on desktop and tablet devices
- **Visual Feedback**: Clear success/error messages

## 🔄 Current Status & Roadmap

### ✅ Implemented Features
- Project identification and planning
- Multi-product management with scenarios
- Direct inputs with monthly variations
- Operating expenses management
- Financing structure analysis
- Basic financial statements

### 🚧 Planned Enhancements
- Advanced financial ratios and metrics
- Sensitivity analysis tools
- Risk assessment modules
- Comparative scenario analysis
- Enhanced reporting with charts and graphs
- Multi-currency support
- Mobile-responsive design improvements
- API for integration with other systems

## 🤝 Contributing

Contributions are welcome! This project is under active development. If you'd like to contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👤 Author

**Jean Jacques Mutabaruka**

- GitHub: [@JeanJacques-Mutabaruka](https://github.com/JeanJacques-Mutabaruka)
- Project Link: [https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01](https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01)
- Live App: [https://findap-agri-fin-model.streamlit.app/](https://findap-agri-fin-model.streamlit.app/)

## 🙏 Acknowledgments

This project was developed to address real challenges faced by:
- Smallholder farmers in developing countries
- Microfinance institutions serving agricultural communities
- Development organizations working in rural areas
- Agricultural researchers and consultants

Special thanks to the agricultural finance community for insights and feedback during development.

## 📧 Contact & Support

For questions, suggestions, or support:
- Open an issue on GitHub
- Visit the [live application](https://findap-agri-fin-model.streamlit.app/)
- Check the in-app documentation

---

**Note**: This is an active project under continuous development. Features and capabilities are being enhanced regularly. Check back for updates or star the repository to follow progress.
