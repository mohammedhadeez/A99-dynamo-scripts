import ifcopenshell
import ifcopenshell.util.element
import pandas as pd


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data, keys are element IDs
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        # Get all attributes using optimized get_info
        # This is faster than iterating __dict__ and safer
        element_data = element.get_info()

        # Additional properties using optimized get_psets
        # This handles all property types and avoids manual traversal
        psets = ifcopenshell.util.element.get_psets(element)
        for pset_name, properties in psets.items():
            # Flatten psets into the main dictionary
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


ifc_path = 'AC20-FZK-Haus.ifc'
output_excel_path = 'AC20-FZK-Haus.xlsx'

if __name__ == "__main__":
    data = extract_ifc_data(ifc_path)
    create_excel(data, output_excel_path)
