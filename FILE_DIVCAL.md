


# Step 1: Load the file 


# Load the dataset
file_path = "Corporate Action.csv"
df = pd.read_csv(file_path)

# Ensure column names are stripped of whitespace
df.columns = df.columns.str.strip()


for every record in df calculate 
	- Dividend value 
	- bonus ratio
	- extract split ratio 
	- combined multiplier
check below code 

# Step 2 : Check if purpose column is present 

Column it contains is  "SYMBOL" "COMPANY NAME"  "PURPOSE" "FACE VALUE" "EX-DATE" "RECORD DATE" 

# Check if 'PURPOSE' column exists
if 'PURPOSE' not in df.columns:
    raise KeyError("The dataset does not contain a 'PURPOSE' column.")


# Step 3 : Calculate the dividend value function name Dividend_Value
	- Check for 'Dividend' Value in 'PURPOSE' column 
	- Extract the numerical value from the text , example ' Dividend - Rs 2.25 Per Share'
	- create a new coliumn 'Dividend' for the numerical value 

# Step 4: Define functions for bonus and split extraction

def bonus_ratio(purpose_text):
    """Extract bonus ratio from text like 'Bonus 1:2' and calculate multiplier."""
   
    try:
        bonus_match = re.search(r'Bonus\s*(\d{1,3}+)\s*:\s*(\d{1,3}+)', purpose_text, re.IGNORECASE)
        if bonus_match:
            bonus_before = int(bonus_match.group(1))
            bonus_after = int(bonus_match.group(2))
            # Multiplier: total shares after bonus / original shares
            multiplier = (bonus_before + bonus_after) / bonus_after
            return multiplier
    except Exception:
        return None
    return None




# Updated split_ratio function to handle patterns like "From Rs 10/- Per Share To Rs 2/- Per Share"
def split_ratio(purpose_text):
    """Extract split ratio from text like 'From Rs 10/- Per Share To Rs 2/- Per Share' and calculate multiplier."""
    try:
        # Regex to capture both prices, allowing optional '/-' and 'Per Share'
        split_match = re.search(r'From\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)\s*(?:/-)?\s*(?:Per\s*Share)?\s*.*?To\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)', purpose_text, re.IGNORECASE)
  
        if split_match:
            original_price = float(split_match.group(1))
            new_price = float(split_match.group(2))
            # Split ratio: original price / new price
            split_factor = original_price / new_price
            return split_factor
    except Exception:
        return None
    return None





# Step 4: Process each filtered record
for _, row in filtered_df.iterrows():
    purpose_text = str(row['PURPOSE'])
    bonus_multiplier = extract_bonus_ratio(purpose_text)
    split_multiplier = extract_split_ratio(purpose_text)

    # Calculate combined multiplier if both exist
    if bonus_multiplier and split_multiplier:
        combined_multiplier = bonus_multiplier * split_multiplier
    else:
        combined_multiplier = None

    results.append({
        'SYMBOL': row['SYMBOL'],
        'COMPANY NAME': row['COMPANY NAME'],
        'Ex Date': row['EX-DATE'],
        'RECORD DATE': row['RECORD DATE'],
        'PURPOSE': purpose_text,
	'Dividen': Dividend_Value
        'Bonus Multiplier': bonus_multiplier,
        'Split Multiplier': split_multiplier,
        'Combined Multiplier': combined_multiplier
    })

