import ifcopenshell
import ifcopenshell.util.element
import pandas as pd


def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data
    # keys are element IDs and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        # Get attributes using get_info() which is faster and cleaner
        # recursive=False prevents fetching referenced objects
        element_data = element.get_info(
            recursive=False, include_identifier=False
        )

        # Get property sets efficiently using ifcopenshell.util.element
        psets = ifcopenshell.util.element.get_psets(element)
        for pset_name, properties in psets.items():
            # Flatten properties into element_data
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
    import os
    # Specify the path to your IFC file and the desired output Excel file path
    # Use relative paths for portability
    ifc_path = os.path.join(os.path.dirname(__file__), 'AC20-FZK-Haus.ifc')
    output_excel_path = os.path.join(
        os.path.dirname(__file__), 'AC20-FZK-Haus.xlsx'
    )

    if not os.path.exists(ifc_path):
        print(f"Error: IFC file not found at {ifc_path}")
    else:
        # Extract data and create the Excel file
        print(f"Processing {ifc_path}...")
        data = extract_ifc_data(ifc_path)
        create_excel(data, output_excel_path)
        print(f"Done. Output saved to {output_excel_path}")
