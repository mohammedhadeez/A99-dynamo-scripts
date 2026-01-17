import ifcopenshell
import ifcopenshell.util.element
import pandas as pd
import os


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data, keys are element IDs
    # and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        # Get all attributes using get_info() (faster than iterating __dict__)
        # Filter out None values to match original behavior
        element_data = {
            k: v for k, v in element.get_info().items() if v is not None
        }

        # Get property sets using get_psets() (faster and handles unwrapping)
        psets = ifcopenshell.util.element.get_psets(element)
        for properties in psets.values():
            # Flatten properties into the main dict
            # Original code flattened all properties directly into element_data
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
    # Specify the path to your IFC file and the desired output Excel file path
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ifc_path = os.path.join(base_dir, 'AC20-FZK-Haus.ifc')
    output_excel_path = os.path.join(base_dir, 'AC20-FZK-Haus.xlsx')

    # Extract data and create the Excel file
    if os.path.exists(ifc_path):
        data = extract_ifc_data(ifc_path)
        create_excel(data, output_excel_path)
        print(f"Excel file created at {output_excel_path}")
    else:
        print(f"File not found: {ifc_path}")
