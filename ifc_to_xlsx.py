import ifcopenshell
import pandas as pd
import sys
import os


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data,
    # keys are element IDs and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        element_data = {}

        # Get all attributes and dynamic properties
        # Optimization: Use get_info() instead of iterating __dict__
        # for 6x+ speedup
        element_data = element.get_info()

        # Additional properties from IsDefinedBy relationships
        for definition in element.IsDefinedBy:
            if definition.is_a('IfcRelDefinesByProperties'):
                property_set = definition.RelatingPropertyDefinition
                if property_set.is_a('IfcPropertySet'):
                    for property in property_set.HasProperties:
                        if property.is_a('IfcPropertySingleValue'):
                            val = property.NominalValue.wrappedValue \
                                if property.NominalValue else None
                            element_data[property.Name] = val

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
    # Use local path or argument
    if len(sys.argv) > 1:
        ifc_path = sys.argv[1]
    else:
        ifc_path = 'AC20-FZK-Haus.ifc'

    output_excel_path = 'AC20-FZK-Haus.xlsx'

    if not os.path.exists(ifc_path):
        print(f"Error: File {ifc_path} not found.")
        sys.exit(1)

    # Extract data and create the Excel file
    print(f"Processing {ifc_path}...")
    data = extract_ifc_data(ifc_path)
    create_excel(data, output_excel_path)
    print(f"Done. Saved to {output_excel_path}")
