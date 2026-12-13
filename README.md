# Swedish Energy market Project 
This is a project to analyse the power flow and the corresponding financial assessment based on the price set by the ENTSO. In the analysis, Sweden has been kept in focus while the power flow within the neighboring countries/zones has been also assessed. 

This analysis can answer potential questions like
1. Which Swedish region contributes the highest for the power flow and which region has the highest cost of electricity over the years.
2. Which neighboring countries/Zones outside Sweden contributes the most to the Swedish Electricity Market.
3. Which regions have a constant flow of power extchange.
4. Which regions have highest average price and which regions have the lowest average prices over a specific timeline.
5. In which region(s) the price of electricity fluctuates the most, and which region(s) the price are the most stable.
6. Which Swedish region benefits financially the most from the power exchange and which Swedish region pays the most?
7. What are some of the anomalies in power Exchanges and pricings? Which region has them and which time period it occurred? Identify those and further investigation could be done for those events. 

## Methodology and Sources
The raw data is retrieved from the public website Svenska Kraftnät data service (https://data.svk.se/). There are other websites those provide the similar data such as ENTSO-E, NordPool, SBC etc, all of them has their own API and methods to retrieve data. The following methodologies have been used to retrieve the data and perform the analysis. 

1. Use APIs to directly retrieve the updated data from the website using python script. Data on the Physical_Power_Flow, Day_Ahead_Price , aFFR_capacity and mFFR_Capacity has been queried where Physical_Power_Flow, Day_Ahead_Price is use for the main analysis.
2. Performing the initial cleaning and structuring of the data as needed using python script.
3. Save the data in CSV, excel or SQL database (DuckDB) using a python script for the ease of access to the data.
4. Directly query the the data from the Clean Excel/CSV/SQL Database to query the data into PowerBI.
5. Add necessary DAX formulas to create additional columns, calculations and measures to perform Analysis.

## Analysis Pages descriptions (WIP)
### Physical and Financial Flow analysis (WIP)

