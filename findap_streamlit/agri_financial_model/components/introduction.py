"""
Introduction/Welcome Page Component
Provides comprehensive introduction and user guide for the Agricultural Financial Modeling System
"""

import streamlit as st


class cls_Introduction:
    """Introduction and Welcome Page Component"""
    
    @staticmethod
    def fn_render():
        """Main render function for Introduction page"""
        
        # Header with logo/banner area
        st.markdown("""
            <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #00B050 0%, #92D050 100%); 
            border-radius: 10px; margin-bottom: 30px;'>
                <h1 style='color: white; font-size: 48px; margin: 0; font-family: Cambria;'>
                    🌾 Agribusiness Financial Modeling System
                </h1>
                <p style='color: white; font-size: 20px; margin-top: 10px;'>
                    Advanced Financial Planning for Agribusiness in Developing Countries
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Welcome message
        st.markdown("""
            ### Welcome! 👋
            
            This comprehensive financial modeling platform is designed specifically for agricultural businesses 
            in Africa and developing countries. Whether you're a farmer, microfinance institution, agricultural 
            consultant, or development organization, this tool provides the sophisticated analysis needed to 
            plan, finance, and manage agricultural projects successfully.
        """)
        
        st.markdown("---")
        
        # What makes this tool different
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
                <div style='background-color: #E6F0E6; padding: 20px; border-radius: 10px; height: 100%;'>
                    <h3 style='color: #00B050;'>🎯 Why This Tool?</h3>
                    <p>Traditional financial models often fail to capture the unique characteristics of 
                    smallholder agriculture. This tool addresses:</p>
                    <ul>
                        <li><strong>High Seasonality</strong>: Monthly variations in production and costs</li>
                        <li><strong>Price Volatility</strong>: Fluctuating input and output prices</li>
                        <li><strong>Multiple Production Modes</strong>: Mechanization and irrigation scenarios</li>
                        <li><strong>Multi-Product Portfolios</strong>: Different crops with different cycles</li>
                        <li><strong>Complex Financing Needs</strong>: Multiple funding sources and timing</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style='background-color: #FFF4E6; padding: 20px; border-radius: 10px; height: 100%;'>
                    <h3 style='color: #FFA500;'>✨ Key Features</h3>
                    <ul>
                        <li><strong>Multi-Product Planning</strong>: Manage diverse crop portfolios</li>
                        <li><strong>Scenario Analysis</strong>: Compare yield, price, and production modes</li>
                        <li><strong>Monthly Projections</strong>: Detailed 5-10 year cashflow forecasts</li>
                        <li><strong>Direct Inputs Tracking</strong>: Comprehensive input cost management</li>
                        <li><strong>OPEX Management</strong>: Operating expense planning and tracking</li>
                        <li><strong>Financing Structure</strong>: Multi-source financing analysis</li>
                        <li><strong>Financial Statements</strong>: Professional reports and exports</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Quick Start Guide
        st.markdown("""
            <h2 style='text-align: center; color: #00B050; margin-top: 30px;'>
                🚀 Quick Start Guide
            </h2>
        """, unsafe_allow_html=True)
        
        # Step-by-step guide with expandable sections
        with st.expander("📝 STEP 1: Project Identification", expanded=False):
            st.markdown("""
                Start by providing basic project information in the **Dashboard** tab:
                
                - **Farmer/Project Details**: Name, location (village, cell, sector, district)
                - **Contact Information**: National ID, phone number, MFI account
                
                This information will appear on all generated reports and helps track projects systematically.
                
                💡 **Tip**: This data is stored for the duration of your session. Make sure to download 
                your work before closing the browser!
            """)
        
        with st.expander("🌱 STEP 2: Production Planning", expanded=False):
            st.markdown("""
                Define what you want to produce:
                
                1. **Select Product**: Choose from crops or livestock in the database
                2. **Farm Size**: Enter area (hectares) or number of livestock units
                3. **Production Timing**: Set start date and duration
                4. **Production Scenarios**:
                   - **Yield Scenario**: Low, Mid, or High yield expectations
                   - **Irrigation**: Irrigated or rain-fed production
                   - **Price Scenario**: Low, Mid, or High market prices
                   - **Mechanization**: Not mechanized, IoT mechanized, or fully mechanized
                
                You can add multiple products with different schedules to create a diverse portfolio.
                
                💡 **Tip**: Start with conservative (Low/Mid) scenarios for realistic planning.
            """)
        
        with st.expander("📦 STEP 3: Configure Direct Inputs", expanded=False):
            st.markdown("""
                Navigate to **Crop Direct Inputs** tab to manage production inputs:
                
                **What are Direct Inputs?**
                - Seeds, seedlings, fertilizers
                - Pesticides, herbicides
                - Fuel and energy
                - Labor (planting, weeding, harvesting)
                - Water and irrigation costs
                
                **How to Configure**:
                1. Add new inputs or upload an Excel template
                2. Set monthly quantities (kg, liters, hours, etc.)
                3. Define monthly unit prices
                4. Set quantity and price factors for 10-year projections
                
                The system automatically calculates costs for different scenarios 
                (mechanized/non-mechanized, irrigated/rain-fed).
                
                💡 **Tip**: Download the template first to see the expected format, then modify and re-upload.
            """)
        
        with st.expander("💼 STEP 4: Set Operating Expenses", expanded=False):
            st.markdown("""
                In the **Operating Expenses** tab, define indirect costs:
                
                **What are Operating Expenses (OPEX)?**
                - Office rent and utilities
                - Administrative salaries
                - Marketing and sales expenses
                - Transportation and logistics
                - Equipment maintenance
                - Insurance and fees
                
                **How to Configure**:
                1. Select expense group and category
                2. Provide description and unit
                3. Set monthly quantities and unit costs
                4. Define yearly factors for growth projections
                
                💡 **Tip**: OPEX is often overlooked but critical for accurate profitability analysis.
            """)
        
        with st.expander("💰 STEP 5: Define Financing Structure", expanded=False):
            st.markdown("""
                Back in the **Dashboard** tab, configure your financing:
                
                **Financing Sources**:
                - **Equity Contribution**: Owner's capital investment
                - **Grants**: Non-repayable funding from donors/government
                - **Other Financing**: Additional capital sources
                - **Amount to Borrow**: Automatically calculated based on total needs
                
                **How it Works**:
                1. The system calculates total financing required based on your inputs
                2. Enter your available equity, grants, and other financing
                3. The loan requirement is automatically computed
                4. Review the period-by-period breakdown
                
                💡 **Tip**: The financing structure shows you exactly when you need capital, 
                helping you negotiate better loan terms.
            """)
        
        with st.expander("📊 STEP 6: Generate Financial Statements", expanded=False):
            st.markdown("""
                Navigate to **Financial Statements** tab to see your results:
                
                **Available Reports**:
                - **Monthly Cashflow Projections**: See exactly when money comes in and goes out
                - **Income Statements**: Revenue, costs, and profitability analysis
                - **Balance Sheets**: Assets, liabilities, and equity positions
                - **Key Financial Ratios**: Performance metrics and indicators
                
                **How to Use**:
                1. Click "Calculate Model" to generate projections
                2. Review monthly breakdowns for each year
                3. Analyze trends and identify potential challenges
                4. Export to Excel for presentations or loan applications
                
                💡 **Tip**: Pay special attention to months with negative cashflow - 
                these are critical periods requiring additional working capital.
            """)
        
        st.markdown("---")
        
        # Who is this for
        st.markdown("""
            <h2 style='text-align: center; color: #00B050; margin-top: 30px;'>
                👥 Who Can Benefit?
            </h2>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
                <div style='background-color: #E3F2FD; padding: 15px; border-radius: 8px; text-align: center;'>
                    <h4>🏦 Financial Institutions</h4>
                    <p style='font-size: 14px;'>
                        Assess agricultural loan applications, structure appropriate products, 
                        and monitor portfolio performance
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style='background-color: #F3E5F5; padding: 15px; border-radius: 8px; text-align: center;'>
                    <h4>👨‍🌾 Farmers & Cooperatives</h4>
                    <p style='font-size: 14px;'>
                        Create detailed business plans, optimize production schedules, 
                        and secure appropriate financing
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
                <div style='background-color: #FFF3E0; padding: 15px; border-radius: 8px; text-align: center;'>
                    <h4>🌍 Development Organizations</h4>
                    <p style='font-size: 14px;'>
                        Evaluate project viability, design support programs, 
                        and track impact of interventions
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col4, col5 = st.columns(2)
        
        with col4:
            st.markdown("""
                <div style='background-color: #E8F5E9; padding: 15px; border-radius: 8px; text-align: center;'>
                    <h4>📈 Agricultural Consultants</h4>
                    <p style='font-size: 14px;'>
                        Provide professional advisory services with data-driven insights 
                        and comprehensive financial analysis
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col5:
            st.markdown("""
                <div style='background-color: #FCE4EC; padding: 15px; border-radius: 8px; text-align: center;'>
                    <h4>🔬 Researchers & Academics</h4>
                    <p style='font-size: 14px;'>
                        Study agricultural business models, conduct feasibility studies, 
                        and analyze sector dynamics
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Important notes and best practices
        st.markdown("""
            <h2 style='text-align: center; color: #00B050; margin-top: 30px;'>
                💡 Best Practices & Tips
            </h2>
        """, unsafe_allow_html=True)
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("""
                <div style='background-color: #FFFDE7; padding: 20px; border-radius: 10px; border-left: 5px solid #FBC02D;'>
                    <h4 style='color: #F57F17; margin-top: 0;'>⚠️ Important Notes</h4>
                    <ul style='margin-bottom: 0;'>
                        <li><strong>Save Your Work</strong>: Download results regularly - data is session-based</li>
                        <li><strong>Start Simple</strong>: Begin with 1-2 products, then expand</li>
                        <li><strong>Use Templates</strong>: Download Excel templates before uploading data</li>
                        <li><strong>Validate Data</strong>: Check uploaded files for errors before calculations</li>
                        <li><strong>Multiple Scenarios</strong>: Run different scenarios to understand risks</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
        
        with col_right:
            st.markdown("""
                <div style='background-color: #E8F5E9; padding: 20px; border-radius: 10px; border-left: 5px solid #4CAF50;'>
                    <h4 style='color: #2E7D32; margin-top: 0;'>✅ Success Tips</h4>
                    <ul style='margin-bottom: 0;'>
                        <li><strong>Be Realistic</strong>: Use conservative estimates for first-time crops</li>
                        <li><strong>Consider Seasons</strong>: Account for rainy/dry season impacts</li>
                        <li><strong>Plan for Gaps</strong>: Identify months with negative cashflow early</li>
                        <li><strong>Diversify</strong>: Mix crops with different cycles to smooth income</li>
                        <li><strong>Review Regularly</strong>: Update assumptions as you gain experience</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Call to action
        st.markdown("""
            <div style='text-align: center; padding: 30px; background-color: #F5F5F5; border-radius: 10px; margin-top: 30px;'>
                <h2 style='color: #00B050; margin-top: 0;'>Ready to Get Started? 🚀</h2>
                <p style='font-size: 18px; color: #555;'>
                    Navigate to the <strong>Dashboard</strong> tab to begin creating your agricultural financial model.
                    If you have questions, refer back to this guide at any time!
                </p>
                <p style='font-size: 16px; color: #777; margin-bottom: 0;'>
                    💚 This tool is under active development. Your feedback helps us improve!
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Footer with additional resources
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        st.markdown("""
            <div style='text-align: center; padding: 20px; border-top: 2px solid #E0E0E0;'>
                <p style='color: #888; font-size: 14px;'>
                    🔗 <strong>GitHub Repository</strong>: 
                    <a href='https://github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01' target='_blank'>
                        github.com/JeanJacques-Mutabaruka/Agri-financial-modelling-01
                    </a>
                </p>
                <p style='color: #888; font-size: 14px; margin-bottom: 0;'>
                    Developed with ❤️ for the agricultural community | © 2025 | Version 1.0 (Beta)
                </p>
            </div>
        """, unsafe_allow_html=True)