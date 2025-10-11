"""
Constants and Default Data
All constants, categories, and default databases
"""

# DIRECTINPUTS_GROUPS
DIRECTINPUTS_GROUPS = [
    'RAW MATERIAL',
    'LABOUR',
    'AGRI MACHINERY',
    'OTHER DIRECT COSTS'
]

# DIRECTINPUTS_CATEGORIES
DIRECTINPUTS_CATEGORIES = [
    'SEEDLINGS',
    'FERTILIZERS',
    'PERMANENT WORKERS',
    'CASUAL WORKERS',
    'FUEL COSTS',
    'AGRI MACHINERY RENT',
    'AGRI MACHINERY DEPRECIATION',
    'OTHER ENERGIES COSTS',
    'DIRECT PACKAGING COSTS',
    'DIRECT STORAGE COSTS',
    'DIRECT TRANSPORT COSTS',
    'OTHER DIRECT COSTS',
]

# MECHANISATION_SCENARIO
MECHANISATION_SCENARIO = [
    'NOT MECHANISED',
    'MECHANISED',
    'NOT APPLICABLE',
]
# IRRIGATION_SCENARIO
IRRIGATION_SCENARIO = [
    'RAIN-FED',
    'IRRIGATED',
    'NOT APPLICABLE',
]

# OPEX Groups
OPEX_GROUPS = [
    'GENERAL EXPENSES',
    'ADMINISTRATIVE EXPENSES',
    'EMPLOYMENT EXPENSES',
    'FINANCE COSTS'
]

# OPEX Categories
OPEX_CATEGORIES = [
    'Travel expense including foreign travels',
    'Advertisement & Marketing',
    'Audit expenses',
    'Legal expense',
    'Bad debts writtenoff',
    'Commissions paid',
    'Consultancy expense',
    'Communication/ telephone expense',
    'Entertainment',
    'Donations',
    'Consumption from store',
    'Rent',
    'Hotel expenses',
    'Electricity',
    'Water',
    'Other utilities',
    'Fuel',
    'Provision for bad and doubtful debts',
    'Repaires for building',
    'Repaires for machinery',
    'Sales promotions other than advertisement',
    'Pre operating expenses or start up expenses',
    'Training expenses',
    'Printing Stationary',
    'Cleaning expenses',
    'Security expenses',
    'Other operating expenses',
    'Payments to subcontrators',
    'Depreciation',
    'Loss on disposal of an asset',
    'Management fees',
    'Research expenses',
    'Decentralised taxes',
    'Royalties',
    'Licence fees',
    'Other administration expenses',
    'Other expenses',
    'Fines and Penalities',
    'Personal consumption',
    'Non supported expenses',
    'Management fees paid',
    'Staff salaries including medical, transport and housing',
    'Bonus',
    'Reimbursement of medical expenses',
    'Leave pay',
    'Wages of non permanent employees',
    'Contribution to retirement fund',
    'Contribution to any other fund',
    'Staff life insurance contribution',
    'Staff welfare expenses( refreshments and restaurant)',
    'other staff costs',
    'Interest expense',
    'Bank charges',
    'Insurance cost',
    'Commitment fees',
    'Realised exchange loss',
    'Unrealised exchange loss',
    'Any other charges',
    'Interests from related parties'
]

# Default Crop Database
DEFAULT_CROP_DATABASE = {
    'Tomatoes': {
        'Mechanized + Irrigated': {
            'cycle': 4,
            'yield': 45000,
            'seeds': 2.5,
            'fertilizer': 400,
            'labor': 120,
            'fuel': 200,
            'storage': 0.05,
            'transport': 0.10
        },
        'Mechanized + Rainfed': {
            'cycle': 5,
            'yield': 35000,
            'seeds': 2.5,
            'fertilizer': 350,
            'labor': 120,
            'fuel': 150,
            'storage': 0.04,
            'transport': 0.08
        },
        'Manual + Irrigated': {
            'cycle': 4,
            'yield': 42000,
            'seeds': 2.5,
            'fertilizer': 400,
            'labor': 450,
            'fuel': 50,
            'storage': 0.05,
            'transport': 0.10
        },
        'Manual + Rainfed': {
            'cycle': 3,
            'yield': 17000,
            'seeds': 1.5,
            'fertilizer': 180,
            'labor': 350,
            'fuel': 20,
            'storage': 0.05,
            'transport': 0.10
        }
    },
    'Peppers': {
        'Mechanized + Irrigated': {
            'cycle': 5,
            'yield': 38000,
            'seeds': 2.0,
            'fertilizer': 380,
            'labor': 140,
            'fuel': 190,
            'storage': 0.05,
            'transport': 0.11
        },
        'Mechanized + Rainfed': {
            'cycle': 6,
            'yield': 28000,
            'seeds': 2.0,
            'fertilizer': 320,
            'labor': 140,
            'fuel': 145,
            'storage': 0.04,
            'transport': 0.09
        },
        'Manual + Irrigated': {
            'cycle': 5,
            'yield': 36000,
            'seeds': 2.0,
            'fertilizer': 380,
            'labor': 480,
            'fuel': 45,
            'storage': 0.05,
            'transport': 0.11
        },
        'Manual + Rainfed': {
            'cycle': 6,
            'yield': 26000,
            'seeds': 2.0,
            'fertilizer': 320,
            'labor': 480,
            'fuel': 30,
            'storage': 0.04,
            'transport': 0.09
        }
    },
    'Onions': {
        'Mechanized + Irrigated': {
            'cycle': 4,
            'yield': 42000,
            'seeds': 4.0,
            'fertilizer': 320,
            'labor': 110,
            'fuel': 170,
            'storage': 0.02,
            'transport': 0.06
        },
        'Mechanized + Rainfed': {
            'cycle': 5,
            'yield': 34000,
            'seeds': 4.0,
            'fertilizer': 280,
            'labor': 110,
            'fuel': 135,
            'storage': 0.02,
            'transport': 0.05
        },
        'Manual + Irrigated': {
            'cycle': 4,
            'yield': 40000,
            'seeds': 4.0,
            'fertilizer': 320,
            'labor': 420,
            'fuel': 40,
            'storage': 0.02,
            'transport': 0.06
        },
        'Manual + Rainfed': {
            'cycle': 5,
            'yield': 32000,
            'seeds': 4.0,
            'fertilizer': 280,
            'labor': 420,
            'fuel': 25,
            'storage': 0.02,
            'transport': 0.05
        }
    }
}

# Default OPEX DataFrame structure
DEFAULT_OPEX_COLUMNS = [
    'GROUP',
    'OPEX CATEGORY',
    'EXPENSE DESCRIPTION',
    'UNIT',
    'UNIT COST',
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sept', 'Oct', 'Nov', 'Dec',
    'QUANTITY FACTOR YEAR 1',
    'QUANTITY FACTOR YEAR 2',
    'QUANTITY FACTOR YEAR 3',
    'QUANTITY FACTOR YEAR 4',
    'QUANTITY FACTOR YEAR 5'
]

# Default OPEX DataFrame structure
DEFAULT_DIRECTINPUTS_COLUMNS = [
    'GROUP',
    'DIRECT_INPUTS CATEGORY',
    'DIRECT_INPUTS DESCRIPTION',
    'MECHANISATION SCENARIO',
    'IRRIGATION SCENARIO',
    'UNIT',
    'UNIT COST',
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sept', 'Oct', 'Nov', 'Dec',
    'QUANTITY FACTOR YEAR 1',
    'QUANTITY FACTOR YEAR 2',
    'QUANTITY FACTOR YEAR 3',
    'QUANTITY FACTOR YEAR 4',
    'QUANTITY FACTOR YEAR 5'
]

# Default Input Prices
DEFAULT_INPUT_PRICES = {
    'seeds': 5.0,
    'fertilizer': 0.8,
    'labor': 3.5,
    'fuel': 1.2
}

# Default Output Prices ($/kg)
DEFAULT_OUTPUT_PRICES = {
    'Tomatoes': 2.5,
    'Carrots': 1.8,
    'Lettuce': 2.2,
    'Peppers': 3.0,
    'Onions': 1.5
}

# Financial Assumptions Defaults
DEFAULT_ASSUMPTIONS = {
    'project_name': 'Vegetable Farm Project',
    'forecast_years': 10,
    'tax_rate': 0.30,
    'wc_receivables': 30,
    'wc_payables': 45,
    'interest_rate': 0.08,
    'loan_term': 5,
    'grace_period': 1,
    'initial_equity': 100000
}

# Month names
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sept', 'Oct', 'Nov', 'Dec']

# cycle': 5,
#             'yield': 32000,
#             'seeds': 2.5,
#             'fertilizer': 350,
#             'labor': 450,
#             'fuel': 30,
#             'storage': 0.04,
#             'transport': 0.08
#         }
#     },
#     'Carrots': {
#         'Mechanized + Irrigated': {
#             'cycle': 3,
#             'yield': 40000,
#             'seeds': 3.0,
#             'fertilizer': 300,
#             'labor': 100,
#             'fuel': 180,
#             'storage': 0.03,
#             'transport': 0.08
#         },
#         'Mechanized + Rainfed': {
#             'cycle': 4,
#             'yield': 32000,
#             'seeds': 3.0,
#             'fertilizer': 250,
#             'labor': 100,
#             'fuel': 140,
#             'storage': 0.03,
#             'transport': 0.07
#         },
#         'Manual + Irrigated': {
#             'cycle': 3,
#             'yield': 38000,
#             'seeds': 3.0,
#             'fertilizer': 300,
#             'labor': 400,
#             'fuel': 40,
#             'storage': 0.03,
#             'transport': 0.08
#         },
#         'Manual + Rainfed': {
#             'cycle': 4,
#             'yield': 30000,
#             'seeds': 3.0,
#             'fertilizer': 250,
#             'labor': 400,
#             'fuel': 25,
#             'storage': 0.03,
#             'transport': 0.07
#         }
#     },
#     'Lettuce': {
#         'Mechanized + Irrigated': {
#             'cycle': 2,
#             'yield': 25000,
#             'seeds': 1.5,
#             'fertilizer': 200,
#             'labor': 80,
#             'fuel': 120,
#             'storage': 0.06,
#             'transport': 0.12
#         },
#         'Mechanized + Rainfed': {
#             'cycle': 3,
#             'yield': 18000,
#             'seeds': 1.5,
#             'fertilizer': 180,
#             'labor': 80,
#             'fuel': 100,
#             'storage': 0.05,
#             'transport': 0.10
#         },
#         'Manual + Irrigated': {
#             'cycle': 2,
#             'yield': 24000,
#             'seeds': 1.5,
#             'fertilizer': 200,
#             'labor': 350,
#             'fuel': 30,
#             'storage': 0.06,
#             'transport': 0.12
#         },
#         'Manual + Rainfed': {
#             '