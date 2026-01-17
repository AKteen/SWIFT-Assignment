# Swift Transit Performance Analysis

## Overview / Problem Statement
This project analyzes shipment tracking data to extract key transit performance metrics and identify patterns in delivery operations. The analysis focuses on understanding transit times, facility touchpoints, delivery success rates, and service type performance to optimize logistics operations.

## Dataset Description
- **File**: `Swift_Assignment_4-Dataset.json`
- **Records**: 99 shipment tracking records
- **Structure**: JSON format with nested tracking details, events, addresses, and service information
- **Key Fields**: trackingNumber, events, service types, addresses, timestamps, package details

## Objectives
1. Extract and flatten complex nested JSON tracking data
2. Calculate transit performance metrics (pickup to delivery times)
3. Analyze facility touchpoints and inter-facility transit times
4. Evaluate delivery success rates and attempt patterns
5. Compare performance across different service types
6. Generate actionable insights for logistics optimization

## Approach (Part-wise Mapping to Assignment)

### Part 1: Data Loading & Exploration
- Load JSON dataset and explore structure
- Identify key data fields and nested relationships

### Part 2: Data Flattening & Processing
- Extract shipment identifiers, addresses, and service details
- Process weight conversions (LB to KG)
- Parse and convert MongoDB timestamps to IST timezone

### Part 3: Transit Performance Metrics
- Calculate total transit hours (pickup to delivery)
- Count facility visits and unique touchpoints
- Measure inter-facility transit times
- Classify delivery attempts and success rates

### Part 4: Analysis & Output Generation
- Generate detailed shipment-level CSV
- Create summary statistics
- Perform service type comparisons

## Output Files
1. **`transit_performance_detailed.csv`** - Complete shipment-level data with all calculated metrics
2. **`transit_performance_summary.csv`** - Key performance indicators and summary statistics
3. **`service_type_comparison.csv`** - Service type performance comparison

## How to Run the Project

### Prerequisites
```bash
pip install pandas pytz
```

### Execution
```bash
cd main
python analyis.py
```

### File Structure
```
swift/
├── data/
│   └── Swift_Assignment_4-Dataset.json
├── main/
│   └── analyis.py
├── README.md
└── [Generated CSV files]
```

## Edge Cases & Assumptions
- **Missing Timestamps**: Handled with None values, excluded from time calculations
- **Invalid Weight Data**: Converted to None when parsing fails
- **Multiple Delivery Events**: Uses last delivery timestamp
- **Missing Pickup Events**: Results in None transit time
- **Facility Detection**: Based on "FACILITY" keyword in arrival location
- **Service Classification**: Express services identified by keywords (EXPRESS, PRIORITY, OVERNIGHT)

## Tech Stack / Libraries Used
- **Python 3.x**
- **pandas** - Data manipulation and CSV generation
- **pytz** - Timezone conversion (UTC to IST)
- **json** - JSON data parsing
- **datetime** - Timestamp processing

## Author
Transit Performance Analysis Project