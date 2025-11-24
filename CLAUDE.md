# CLAUDE.md - AI Assistant Guide

**Last Updated:** 2025-11-24
**Project:** Agribusiness Financial Modeling System
**Version:** 1.0.0

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Technology Stack](#technology-stack)
3. [Codebase Structure](#codebase-structure)
4. [Naming Conventions](#naming-conventions)
5. [Development Setup](#development-setup)
6. [Architectural Patterns](#architectural-patterns)
7. [Session State Management](#session-state-management)
8. [Key Components](#key-components)
9. [Development Workflows](#development-workflows)
10. [Best Practices for AI Assistants](#best-practices-for-ai-assistants)

---

## 🎯 Project Overview

### Purpose
An advanced financial modeling platform designed specifically for agricultural businesses in Africa and developing countries. This Streamlit-based application provides comprehensive financial planning, cashflow projections, and financing structure analysis tailored to smallholder agriculture.

### Key Features
- **Multi-product portfolios** with different production schedules
- **Seasonal variations** in resource consumption and production
- **Multiple production modes** (mechanized/non-mechanized, irrigated/rain-fed)
- **Monthly cashflow projections** over 5-10 year horizons
- **Scenario analysis** (yield, irrigation, pricing, mechanization)
- **Excel-based data import/export** for all components

### Live Application
- **Production URL:** https://findap-agri-fin-model.streamlit.app/
- **Repository:** https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01

### Target Users
- Financial institutions (microfinance, banks, insurance companies)
- Agricultural cooperatives
- Development organizations & donors
- Farmers & agribusiness entrepreneurs
- Agricultural consultants & researchers

---

## 🛠️ Technology Stack

### Core Framework
- **Streamlit** (v1.41.1) - Web application framework
- **Python** (3.8+, development uses 3.11)

### Key Dependencies
- **pandas** (v2.2.3) - Data manipulation and analysis
- **openpyxl** (v3.1.0) - Excel file handling
- **python-dateutil** (v2.9.0) - Date/time utilities
- **streamlit-aggrid** (v1.1.0) - Interactive data grids
- **plotly** (v5.24.1) - Interactive visualizations
- **altair** (v5.5.0) - Declarative visualizations

### Additional Tools
- **Django** (v5.1.3) - Backend framework (for API/extended functionality)
- **boto3/botocore** - AWS integration
- **reportlab** (v4.4.1) - PDF generation
- **python-docx** (v1.1.2) - Word document generation

### Development Environment
- **Dev Container** - Python 3.11 on Debian Bookworm
- **VS Code Extensions:** ms-python.python, ms-python.vscode-pylance

---

## 📁 Codebase Structure

```
Agri-financial-modelling-01/
│
├── .devcontainer/
│   └── devcontainer.json          # Dev container configuration
│
├── findap_streamlit/              # Main application package
│   ├── agri_financial_model/      # Agricultural financial model module
│   │   ├── components/            # UI components (2,762 total lines)
│   │   │   ├── __init__.py
│   │   │   ├── dashboard.py       # Project info, products, financing
│   │   │   ├── introduction.py    # Welcome page
│   │   │   ├── crop_selection.py  # Crop database management (DEPRECATED)
│   │   │   ├── crop_direct_inputs.py  # Direct inputs (seeds, labor, etc.)
│   │   │   ├── assumptions.py     # Financial assumptions & parameters
│   │   │   ├── operating_expenses.py  # OPEX management
│   │   │   ├── assets.py          # Asset management & depreciation
│   │   │   └── financial_statements.py # Reports & projections
│   │   │
│   │   ├── models/                # Data models and constants
│   │   │   ├── constants.py       # Default databases & constants
│   │   │   ├── crop_database.py   # Crop data models
│   │   │   ├── asset_model.py     # Asset data structures
│   │   │   └── opex_model.py      # Operating expense models
│   │   │
│   │   ├── utils/                 # Utility functions
│   │   │   ├── data_handler.py    # Data I/O, Excel operations
│   │   │   ├── calculations.py    # Financial calculations
│   │   │   ├── formatters.py      # Data formatting utilities
│   │   │   └── validators.py      # Input validation
│   │   │
│   │   ├── data/                  # Sample data files (Excel)
│   │   │   ├── Direct_inputs_complete_*.xlsx
│   │   │   └── opex_data*.xlsx
│   │   │
│   │   ├── __init__.py            # Module exports (cls_AgriFinancialModel)
│   │   └── main_controller.py     # Main entry point & tab orchestration
│   │
│   ├── Loan_schedule.py           # Loan management (legacy)
│   ├── comparison.py              # Comparison analysis (legacy)
│   ├── ebm_etax_data_analysis.py  # Tax data analysis (legacy)
│   ├── home.py                    # Home page (legacy)
│   ├── Xlsfiles_optimhandler.py   # Excel optimization
│   └── cv_templates/              # CV templates (unrelated feature)
│
├── Findap_mediafiles/             # Media assets (images, logos)
│
├── main.py                        # Application entry point
├── requirements.txt               # Python dependencies (145 packages)
├── .gitignore                     # Git ignore rules
├── README.md                      # Project documentation
└── file_processing.log            # Processing log file (ignored)
```

### Module Architecture

```
main.py (Entry Point)
    └── findap_streamlit.agri_financial_model.cls_AgriFinancialModel
            └── main_controller.py (Tab Orchestration)
                    ├── components/dashboard.py
                    ├── components/introduction.py
                    ├── components/crop_direct_inputs.py
                    ├── components/assumptions.py
                    ├── components/operating_expenses.py
                    ├── components/assets.py
                    └── components/financial_statements.py
```

---

## 🏷️ Naming Conventions

### File and Directory Naming
- **Python files:** `lowercase_with_underscores.py`
- **Directories:** `lowercase_with_underscores/`
- **Excel files:** `PascalCase_Description_YYYY-MM-DD_HHMM.xlsx`

### Python Code Conventions

#### Classes
```python
class cls_ClassName:  # PREFIX: cls_
    """All classes prefixed with 'cls_'"""
    pass
```

#### Functions/Methods
```python
def fn_function_name():  # PREFIX: fn_
    """All functions/methods prefixed with 'fn_'"""
    pass
```

#### Variables
```python
# Strings
str_variable_name = "value"  # PREFIX: str_

# Objects/DataFrames
obj_menu_findata = "value"   # PREFIX: obj_
df_uploaded = pd.DataFrame() # PREFIX: df_

# Session state keys (Agricultural module)
st.session_state.agri_crops = []              # PREFIX: agri_
st.session_state.agri_directInputs_quantities = None
st.session_state.agri_crop_database = None
st.session_state.agri_opex_data = None
st.session_state.agri_assumptions = {}
st.session_state.agri_results = None
```

#### Streamlit Session State Keys
All agricultural model session state variables use the `agri_` prefix:
- `agri_crops` - List of selected crops/products
- `agri_directInputs_quantities` - Direct input quantities dataframe
- `agri_directInputs_prices` - Direct input prices dataframe
- `agri_assets` - List of assets
- `agri_crop_database` - Crop database dataframe
- `agri_opex_data` - Operating expenses dataframe
- `agri_assumptions` - Financial assumptions dictionary
- `agri_expenses` - Expense data dictionary
- `agri_results` - Financial calculation results
- `agri_project_info` - Project identification data
- `agri_scenarios` - Production scenarios
- `agri_products` - Product list

---

## 🚀 Development Setup

### Local Development

```bash
# Clone repository
git clone https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01.git
cd Agri-financial-modelling-01

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run main.py
```

### Dev Container (Recommended)

The project includes a `.devcontainer/devcontainer.json` configuration:

```json
{
  "name": "Python 3",
  "image": "mcr.microsoft.com/devcontainers/python:1-3.11-bookworm",
  "updateContentCommand": "pip3 install --user -r requirements.txt; pip3 install --user streamlit",
  "postAttachCommand": {
    "server": "streamlit run main.py --server.enableCORS false --server.enableXsrfProtection false"
  },
  "forwardPorts": [8501]
}
```

**Features:**
- Auto-installs requirements on container creation
- Auto-starts Streamlit server on port 8501
- Includes Python and Pylance extensions

### Running the Application

**Local:**
```bash
streamlit run main.py
```

**Dev Container:**
- Application starts automatically on port 8501
- Access at `http://localhost:8501`

---

## 🏗️ Architectural Patterns

### 1. Component-Based Architecture

Each feature is encapsulated in a component class with a static `fn_render()` method:

```python
class cls_ComponentName:
    """Component description"""

    @staticmethod
    def fn_render():
        """Render the component UI"""
        st.header("Component Title")
        # Component logic here
```

### 2. Session State Management

**Initialization Pattern:**
```python
def fn_initialize_session_state():
    """Initialize all session state variables"""
    if 'agri_crops' not in st.session_state:
        st.session_state.agri_crops = []
    if 'agri_directInputs_quantities' not in st.session_state:
        st.session_state.agri_directInputs_quantities = None
    # ... more initializations
```

**Access Pattern:**
```python
# Read from session state
crops = st.session_state.agri_crops

# Write to session state
st.session_state.agri_crops.append(new_crop)

# Update session state
st.session_state.agri_assumptions = updated_assumptions
```

### 3. Tab-Based Navigation

Main controller uses Streamlit tabs for navigation:

```python
tab0, tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏠 Welcome",
    "📊 Dashboard",
    "🌱⚙️ Products Inputs",
    "⚙️ Assumptions",
    "💰 Operating Expenses",
    "🏭 Assets",
    "📈 Financial Statements",
])

with tab0:
    introduction.cls_Introduction.fn_render()
with tab1:
    dashboard.cls_Dashboard.fn_render()
# ... etc
```

### 4. Data Handler Pattern

Centralized data operations in `utils/data_handler.py`:

```python
class cls_DataHandler:
    @staticmethod
    def fn_convert_df_to_crop_db(df):
        """Convert dataframe to crop database"""
        pass

    @staticmethod
    def fn_export_to_excel(data, filename):
        """Export data to Excel"""
        pass
```

### 5. Custom CSS Styling

Custom CSS applied via `st.markdown()` with `unsafe_allow_html=True`:

```python
st.markdown("""
    <style>
        .stTabs [data-baseweb="tab-list"] button[data-testid="stTab"]:nth-child(1) {
            background-color: #4A90E2;
            color: white;
        }
    </style>
""", unsafe_allow_html=True)
```

---

## 🔄 Session State Management

### State Variables by Component

| Component | Session State Variables | Type | Purpose |
|-----------|------------------------|------|---------|
| Dashboard | `agri_project_info` | dict | Farmer/project information |
| Dashboard | `agri_scenarios` | dict | Production scenarios |
| Dashboard | `agri_products` | list | Product list |
| Crop Selection | `agri_crop_database` | DataFrame | Crop database |
| Crop Selection | `agri_crops` | list | Selected crops |
| Direct Inputs | `agri_directInputs_quantities` | DataFrame | Input quantities |
| Direct Inputs | `agri_directInputs_prices` | DataFrame | Input prices |
| Assets | `agri_assets` | list | Asset list |
| Assumptions | `agri_assumptions` | dict | Financial assumptions |
| OPEX | `agri_opex_data` | DataFrame | Operating expenses |
| OPEX | `agri_expenses` | dict | Expense categories |
| Statements | `agri_results` | DataFrame/dict | Financial calculations |

### Persistence Rules

1. **Session Scope:** All state persists within a user session
2. **Tab Navigation:** State maintained across tab switches
3. **Rerun Safety:** Always check if state exists before accessing
4. **Initialization:** All state initialized in `fn_initialize_session_state()`

---

## 🧩 Key Components

### 1. Dashboard (`components/dashboard.py`)

**Responsibilities:**
- Project identification (farmer info, location, contacts)
- Product selection and configuration
- Financing structure (equity, grants, debt)
- Production scenarios (yield, irrigation, pricing, mechanization)

**Key Functions:**
- Farmer/project information form
- Product addition/removal
- Financing calculations
- Scenario selection

### 2. Introduction (`components/introduction.py`)

**Responsibilities:**
- Welcome message
- Application overview
- User guide
- Feature highlights

### 3. Crop Direct Inputs (`components/crop_direct_inputs.py`)

**Responsibilities:**
- Input management (seeds, fertilizers, labor, fuel, etc.)
- Monthly quantity and price variations
- 10-year projection factors
- Cost summaries
- Excel import/export

**Data Structure:**
- Quantities table (inputs × months)
- Prices table (inputs × months)
- Projection factors (yearly multipliers)

### 4. Assumptions (`components/assumptions.py`)

**Responsibilities:**
- Financial parameters (interest rates, tax rates, etc.)
- Loan terms and conditions
- Depreciation rates
- Working capital requirements

### 5. Operating Expenses (`components/operating_expenses.py`)

**Responsibilities:**
- Indirect cost tracking (utilities, rent, admin, etc.)
- Monthly expense distributions
- Multi-year expense projections
- Category-based organization

### 6. Assets (`components/assets.py`)

**Responsibilities:**
- Asset tracking (equipment, buildings, vehicles)
- Depreciation calculations
- Asset lifecycle management
- Capital expenditure planning

### 7. Financial Statements (`components/financial_statements.py`)

**Responsibilities:**
- Monthly cashflow projections
- Income statements
- Balance sheets
- Financial metrics dashboard
- Report generation and export

---

## 🔧 Development Workflows

### Adding a New Component

1. **Create component file:**
   ```bash
   touch findap_streamlit/agri_financial_model/components/new_component.py
   ```

2. **Implement component class:**
   ```python
   import streamlit as st

   class cls_NewComponent:
       """Component description"""

       @staticmethod
       def fn_render():
           """Render the component UI"""
           st.header("New Component")
           # Component logic
   ```

3. **Register in `components/__init__.py`:**
   ```python
   from . import new_component

   __all__ = [
       # ... existing components
       'new_component',
   ]
   ```

4. **Add to main controller tabs:**
   ```python
   # In main_controller.py
   from findap_streamlit.agri_financial_model.components import new_component

   # In fn_render_main():
   tab_new = st.tabs([..., "🆕 New Component"])
   with tab_new:
       new_component.cls_NewComponent.fn_render()
   ```

5. **Initialize session state (if needed):**
   ```python
   # In fn_initialize_session_state():
   if 'agri_new_component_data' not in st.session_state:
       st.session_state.agri_new_component_data = None
   ```

### Adding a Data Model

1. **Create model file:**
   ```bash
   touch findap_streamlit/agri_financial_model/models/new_model.py
   ```

2. **Define model structure:**
   ```python
   class cls_NewModel:
       """Model description"""

       DEFAULT_DATA = {
           'field1': 'value1',
           'field2': 'value2',
       }

       @staticmethod
       def fn_create_default():
           """Create default instance"""
           return cls_NewModel.DEFAULT_DATA.copy()
   ```

### Adding a Utility Function

1. **Choose appropriate utility file:**
   - `data_handler.py` - Data I/O operations
   - `calculations.py` - Financial calculations
   - `formatters.py` - Data formatting
   - `validators.py` - Input validation

2. **Add static method:**
   ```python
   class cls_DataHandler:
       @staticmethod
       def fn_new_utility_function(param1, param2):
           """Function description"""
           # Implementation
           return result
   ```

### Working with Excel Files

**Export Pattern:**
```python
import pandas as pd
from io import BytesIO

# Create DataFrame
df = pd.DataFrame(data)

# Create Excel writer
buffer = BytesIO()
with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='Sheet1', index=False)

# Provide download button
st.download_button(
    label="Download Excel",
    data=buffer.getvalue(),
    file_name="export.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
```

**Import Pattern:**
```python
uploaded_file = st.file_uploader("Upload Excel", type=['xlsx'])
if uploaded_file:
    df = pd.read_excel(uploaded_file)
    # Process dataframe
```

---

## ✅ Best Practices for AI Assistants

### 1. Code Style Compliance

**ALWAYS follow these conventions:**
- ✅ Prefix classes with `cls_`
- ✅ Prefix functions/methods with `fn_`
- ✅ Prefix session state keys with `agri_`
- ✅ Prefix string variables with `str_`
- ✅ Prefix DataFrames with `df_`
- ✅ Use static methods for component rendering
- ✅ Use docstrings for all classes and methods

**Example:**
```python
class cls_MyComponent:
    """Component for managing XYZ"""

    @staticmethod
    def fn_render():
        """Render the component UI"""
        str_title = "My Component Title"
        st.header(str_title)
```

### 2. Session State Management

**ALWAYS:**
- ✅ Initialize session state in `fn_initialize_session_state()`
- ✅ Check if state exists before accessing
- ✅ Use `agri_` prefix for all agricultural model state
- ✅ Document session state variables in component docstrings

**Example:**
```python
# Initialize
if 'agri_new_data' not in st.session_state:
    st.session_state.agri_new_data = []

# Access safely
if st.session_state.agri_new_data:
    data = st.session_state.agri_new_data
```

### 3. Component Development

**Structure:**
```python
class cls_ComponentName:
    """
    Component description

    Session State:
        - agri_component_data: Description
        - agri_component_config: Description
    """

    @staticmethod
    def fn_render():
        """Render the component UI"""
        # 1. Header
        st.header("Component Title")

        # 2. Instructions/Description
        st.info("Component instructions")

        # 3. Main content
        col1, col2 = st.columns(2)
        with col1:
            # Left column content
            pass
        with col2:
            # Right column content
            pass

        # 4. Action buttons
        if st.button("Save"):
            # Save logic
            st.success("Saved successfully")
```

### 4. Error Handling

**ALWAYS:**
- ✅ Validate user inputs
- ✅ Provide clear error messages
- ✅ Use `st.error()` for errors
- ✅ Use `st.warning()` for warnings
- ✅ Use `st.success()` for success messages
- ✅ Use `st.info()` for informational messages

**Example:**
```python
if uploaded_file is None:
    st.warning("Please upload a file first")
    return

try:
    df = pd.read_excel(uploaded_file)
    if df.empty:
        st.error("The uploaded file is empty")
        return
    st.success("File uploaded successfully")
except Exception as e:
    st.error(f"Error reading file: {str(e)}")
    return
```

### 5. Excel File Handling

**Template Format:**
- ✅ Use descriptive sheet names
- ✅ Include headers in row 1
- ✅ Use consistent column naming
- ✅ Validate column names on import
- ✅ Provide sample files in `data/` directory

**Example:**
```python
REQUIRED_COLUMNS = ['Name', 'Quantity', 'Price', 'Unit']

def fn_validate_excel(df):
    """Validate Excel file structure"""
    missing_cols = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing_cols:
        st.error(f"Missing columns: {', '.join(missing_cols)}")
        return False
    return True
```

### 6. Financial Calculations

**ALWAYS:**
- ✅ Use pandas for tabular calculations
- ✅ Handle division by zero
- ✅ Round monetary values to 2 decimal places
- ✅ Use proper date handling with pandas datetime
- ✅ Document calculation formulas in comments

**Example:**
```python
def fn_calculate_monthly_cost(df_quantities, df_prices):
    """
    Calculate monthly costs for direct inputs

    Formula: Monthly Cost = Quantity × Price

    Args:
        df_quantities: DataFrame with input quantities
        df_prices: DataFrame with input prices

    Returns:
        DataFrame with monthly costs
    """
    df_cost = df_quantities * df_prices
    return df_cost.round(2)
```

### 7. UI/UX Guidelines

**Layout:**
- ✅ Use `st.columns()` for side-by-side content
- ✅ Use `st.expander()` for collapsible sections
- ✅ Use `st.tabs()` for related content groups
- ✅ Use color-coding for different sections (see custom CSS)
- ✅ Provide clear instructions and help text

**Forms:**
- ✅ Use `st.form()` for grouped inputs
- ✅ Label all inputs clearly
- ✅ Provide sensible default values
- ✅ Use appropriate input types (number_input, date_input, etc.)
- ✅ Add validation before form submission

**Example:**
```python
with st.form("my_form"):
    str_name = st.text_input("Name", help="Enter your name")
    int_age = st.number_input("Age", min_value=0, max_value=120, value=25)

    submitted = st.form_submit_button("Submit")
    if submitted:
        if not str_name:
            st.error("Name is required")
        else:
            st.success(f"Form submitted for {str_name}")
```

### 8. Data Persistence

**NEVER:**
- ❌ Store large datasets directly in session state
- ❌ Modify session state without checking existence
- ❌ Use global variables
- ❌ Store file upload objects in session state

**ALWAYS:**
- ✅ Extract data from uploaded files immediately
- ✅ Store processed data (DataFrames) in session state
- ✅ Clear large temporary data when no longer needed
- ✅ Use callbacks for state updates when appropriate

### 9. Testing New Features

**Before Committing:**
1. ✅ Test all user workflows
2. ✅ Test with empty/invalid data
3. ✅ Test Excel import/export
4. ✅ Test session state persistence across tabs
5. ✅ Test with sample data files
6. ✅ Verify no console errors
7. ✅ Test on different screen sizes (Streamlit is responsive)

### 10. Documentation

**ALWAYS document:**
- ✅ Class purpose and responsibilities
- ✅ Session state variables used
- ✅ Function parameters and return values
- ✅ Complex calculation formulas
- ✅ Data structures and expected formats
- ✅ External dependencies (if any)

**Example:**
```python
class cls_DirectInputs:
    """
    Manages direct inputs for agricultural production

    This component handles:
    - Input quantity management (seeds, fertilizers, labor, etc.)
    - Input price management with monthly variations
    - 10-year projection calculations
    - Excel import/export functionality

    Session State:
        - agri_directInputs_quantities (DataFrame): Input quantities by month
          Format: rows=inputs, columns=months (Jan-Dec)
        - agri_directInputs_prices (DataFrame): Input prices by month
          Format: rows=inputs, columns=months (Jan-Dec)

    Data Format:
        Quantities DataFrame:
            Index: Input names (str)
            Columns: ['Jan', 'Feb', ..., 'Dec']
            Values: Numeric quantities

        Prices DataFrame:
            Index: Input names (str)
            Columns: ['Jan', 'Feb', ..., 'Dec']
            Values: Numeric prices per unit
    """
```

### 11. Common Pitfalls to Avoid

**❌ DON'T:**
- Hardcode file paths (use relative paths)
- Use `st.experimental_*` features (deprecated)
- Create infinite loops with state updates
- Forget to handle None/empty data
- Mix business logic with UI rendering
- Use mutable default arguments
- Forget to close file handles
- Leave debug print statements

**✅ DO:**
- Use constants for magic numbers
- Separate data processing from rendering
- Provide clear user feedback
- Handle edge cases gracefully
- Follow the existing code patterns
- Keep functions focused and small
- Use meaningful variable names
- Add type hints where helpful

### 12. Git Workflow

**Branch Naming:**
```
claude/claude-md-<identifier>-<session-id>
```

**Commit Messages:**
```
feat: Add new component for XYZ
fix: Resolve session state issue in ABC
docs: Update CLAUDE.md with new patterns
refactor: Simplify data handler logic
```

**Before Pushing:**
1. ✅ Test locally with `streamlit run main.py`
2. ✅ Verify no breaking changes
3. ✅ Update documentation if needed
4. ✅ Check for console errors/warnings
5. ✅ Verify Excel import/export works
6. ✅ Test across multiple tabs

---

## 📚 Additional Resources

### Streamlit Documentation
- **Official Docs:** https://docs.streamlit.io/
- **API Reference:** https://docs.streamlit.io/library/api-reference
- **Cheat Sheet:** https://docs.streamlit.io/library/cheatsheet

### Pandas Documentation
- **Official Docs:** https://pandas.pydata.org/docs/
- **User Guide:** https://pandas.pydata.org/docs/user_guide/index.html

### Project-Specific
- **Live App:** https://findap-agri-fin-model.streamlit.app/
- **GitHub Issues:** https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01/issues
- **README:** See `README.md` for user-facing documentation

---

## 🔍 Quick Reference

### Common Tasks

**Read from session state:**
```python
crops = st.session_state.agri_crops
```

**Write to session state:**
```python
st.session_state.agri_crops = new_crops_list
```

**Create download button for Excel:**
```python
buffer = BytesIO()
df.to_excel(buffer, index=False)
st.download_button("Download", buffer.getvalue(), "file.xlsx")
```

**Upload Excel file:**
```python
file = st.file_uploader("Upload", type=['xlsx'])
if file:
    df = pd.read_excel(file)
```

**Display editable dataframe:**
```python
edited_df = st.data_editor(df, num_rows="dynamic")
```

**Create form:**
```python
with st.form("my_form"):
    input1 = st.text_input("Label")
    if st.form_submit_button("Submit"):
        # Process
```

---

## 📝 Change Log

| Date | Version | Changes |
|------|---------|---------|
| 2025-11-24 | 1.0.0 | Initial CLAUDE.md creation |

---

## 🤝 Contributing

When contributing to this project:

1. Follow all naming conventions strictly
2. Test changes thoroughly before committing
3. Update this document if adding new patterns
4. Document all session state variables
5. Provide sample data for new features
6. Write clear commit messages
7. Update README.md for user-facing changes

---

**For Questions or Issues:**
- Open a GitHub issue
- Contact: [@JeanJacques-Mutabaruka](https://github.com/JeanJacques-Mutabaruka)

---

*This document is maintained for AI assistants working with this codebase. Keep it updated as the project evolves.*
