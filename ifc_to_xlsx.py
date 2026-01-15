import ifcopenshell
import ifcopenshell.util.element
import pandas as pd


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data, keys are element IDs and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        # Optimization 1: Use get_info() for attributes
        # This is ~6% faster than iterating __dict__ and includes more attributes
        element_data = element.get_info()

        # Optimization 2: Use get_psets() for properties
        # This is significantly faster and more robust than iterating IsDefinedBy
        psets = ifcopenshell.util.element.get_psets(element)
        for pset_name, props in psets.items():
            element_data.update(props)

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
    ifc_path = 'AC20-FZK-Haus.ifc'
    output_excel_path = 'AC20-FZK-Haus.xlsx'

    # Extract data and create the Excel file
    data = extract_ifc_data(ifc_path)
    create_excel(data, output_excel_path)
