import ifcopenshell
import ifcopenshell.util.element
import pandas as pd


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data, keys are element IDs
    # and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        # Optimization: Use get_info() and get_psets()
        # instead of iterating __dict__ and IsDefinedBy manually.

        # Get attributes (GlobalId, Name, etc.)
        element_data = element.get_info()

        # Get property sets (exclude quantities to match legacy behavior)
        psets = ifcopenshell.util.element.get_psets(
            element, psets_only=True
        )
        for pset_values in psets.values():
            element_data.update(pset_values)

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
    import os
    # Specify the path to your IFC file and the desired output Excel file path
    # Use relative path if file exists, else use a placeholder or raise error
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ifc_path = os.path.join(base_dir, 'AC20-FZK-Haus.ifc')
    output_excel_path = os.path.join(base_dir, 'AC20-FZK-Haus.xlsx')

    if os.path.exists(ifc_path):
        # Extract data and create the Excel file
        data = extract_ifc_data(ifc_path)
        create_excel(data, output_excel_path)
        print(f"Data extracted to {output_excel_path}")
    else:
        print(f"IFC file not found at {ifc_path}")
