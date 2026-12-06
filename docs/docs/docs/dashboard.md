# Dashboard Documentation

## 1. Overview

The Kenya Household Cashflow Analytics dashboard is built using Metabase and connected to the PostgreSQL database `kfd`.

It provides an analytical view of household financial transactions, focusing on income, expenditure, net cashflow, transaction categories, regional activity, payment methods and large financial shocks.

The dashboard uses the `household_cashflow_clean` table as its primary data source.

## 2. Key Performance Indicators

The dashboard contains four key performance indicators (KPIs).

| KPI | Value | Description |
|---|---:|---|
| Total Inflows | KES 82,934,970 | Total value of incoming transactions |
| Total Outflows | KES 76,394,712 | Total value of outgoing transactions |
| Net Cashflow | KES 6,540,258 | Difference between total inflows and outflows |
| Total Transactions | 369,570 | Number of clean transaction records |

### Net Cashflow Calculation

Net cashflow is calculated as:

`Net Cashflow = Total Inflows - Total Outflows`

Using the project results:

`82,934,970 - 76,394,712 = 6,540,258`

The resulting net cashflow is positive.

## 3. Analytical Visualisations

The dashboard contains six analytical visualisations.

### 3.1 Monthly Cashflow Trend

**Purpose:** Analyse how household inflows and outflows change over time.

The visualisation compares monthly incoming and outgoing transaction values.

**Analytical value:**
- Identifies changes in monthly cashflow.
- Highlights periods of higher inflows or outflows.
- Supports examination of household financial patterns over time.

### 3.2 Cashflow by Category

**Purpose:** Examine the distribution of financial activity across standardised transaction categories.

**Analytical value:**
- Identifies categories associated with higher transaction values.
- Supports comparison of inflows and outflows across categories.
- Helps identify major components of household financial activity.

### 3.3 Regional Cashflow Analysis

**Purpose:** Compare household financial activity across regions.

The analysis uses `region_id` to group transaction records.

**Analytical value:**
- Compares transaction volumes across regions.
- Examines regional inflows and outflows.
- Supports regional household cashflow comparisons.

### 3.4 Cashflow by Payment Method

**Purpose:** Examine financial activity according to the recorded payment method.

**Analytical value:**
- Identifies commonly used payment methods.
- Compares transaction counts and values.
- Examines the contribution of different payment methods to total cashflow.

### 3.5 Household Cashflow Analysis

**Purpose:** Examine transaction activity and net cashflow at household level.

The visualisation focuses on the top 15 households according to the query's net cashflow ordering.

**Analytical value:**
- Compares household inflows and outflows.
- Highlights differences in household net cashflow.
- Supports household-level financial analysis.

### 3.6 Large Financial Shocks Analysis

**Purpose:** Compare transactions classified as large financial shocks against normal transactions.

The analysis uses the `is_large_shock` boolean field.

**Analytical value:**
- Compares transaction counts between the two groups.
- Examines differences in transaction values.
- Compares average transaction amounts.
- Supports investigation of unusually large financial transactions.

## 4. Key Financial Findings

Based on the current dashboard results:

1. Total recorded inflows exceed total recorded outflows.
2. The dataset has a positive aggregate net cashflow of KES 6,540,258.
3. The clean analytical table contains 369,570 transaction records.
4. The dashboard enables analysis across monthly periods, categories, regions, payment methods and households.
5. The large financial shocks analysis provides a basis for examining exceptional transaction values.

These findings describe the aggregate dataset and should not automatically be interpreted as evidence that every household has positive cashflow.

## 5. Data Source

**Database:** `kfd`

**Primary table:** `public.household_cashflow_clean`

The dashboard uses the following fields:

- `transaction_date`
- `amount`
- `direction`
- `signed_amount`
- `standardised_category`
- `household_id`
- `region_id`
- `mode_of_payment`
- `is_large_shock`

## 6. Limitations and Interpretation

- Aggregate cashflow does not describe the financial position of every individual household.
- Regional comparisons depend on the completeness and accuracy of region identifiers.
- The large financial shock classification depends on the project's underlying classification logic.
- Missing or inconsistent source information may affect some analytical results.
- The dashboard represents the records loaded into the clean analytical table and should be interpreted within the dataset's scope.

## 7. Conclusion

The Metabase dashboard provides an accessible business intelligence layer over the project's PostgreSQL analytical table.

It demonstrates how processed household transaction data can be converted into KPIs and visualisations that support financial analysis and data-driven decision-making.
