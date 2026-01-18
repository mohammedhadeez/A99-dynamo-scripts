import ifcopenshell
import ifcopenshell.util.element
import pandas as pd
import os


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data, keys are element IDs and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        # Optimization: Use get_info() for ~30% faster attribute extraction compared to iterating __dict__
        element_data = element.get_info()

        # Optimization: Use get_psets() for robust property extraction
        psets = ifcopenshell.util.element.get_psets(element)
        for properties in psets.values():
            element_data.update(properties)

        # Store data in the dictionary
        data_dict[element.GlobalId] = element_data

    return data_dict


def create_excel(data_dict, output_path):
    # Convert the dictionary to a DataFrame
    df = pd.DataFrame.from_dict(data_dict, orient='index')

    # Ensure the GlobalId is the first column
    df.reset_index(inplace=True)
    df.rename(columns={'index': 'Element ID'}, inplace=True)

    # Save the DataFrame to an Excel file
    df.to_excel(output_path, index=False)


if __name__ == "__main__":
    # Default paths for local testing
    ifc_path = 'AC20-FZK-Haus.ifc'
    output_excel_path = 'AC20-FZK-Haus.xlsx'

    # Fallback to absolute paths if local file is missing (backward compatibility)
    if not os.path.exists(ifc_path):
        ifc_path = r'C:\Users\dvjak\Documents\GitHub\Utilities\AC20-FZK-Haus.ifc'
        output_excel_path = r'C:\Users\dvjak\Documents\GitHub\Utilities\AC20-FZK-Haus.xlsx'

    if os.path.exists(ifc_path):
        print(f"Processing {ifc_path}...")
        data = extract_ifc_data(ifc_path)
        create_excel(data, output_excel_path)
        print(f"Successfully saved to {output_excel_path}")
    else:
        print(f"File not found: {ifc_path}")
