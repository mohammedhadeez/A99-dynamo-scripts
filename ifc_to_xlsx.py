import ifcopenshell
import pandas as pd
import os

def extract_ifc_data(ifc_path):
    # Load the IFC file
    ifc_file = ifcopenshell.open(ifc_path)

    # Prepare a dictionary to hold data, keys are element IDs and values are dicts of parameters
    data_dict = {}

    # Iterate over all elements in the IFC file
    for element in ifc_file.by_type('IfcProduct'):
        element_data = {}

        # Get all attributes and dynamic properties
        for attr in element.__dict__.keys():
            # Skip 'id' and 'type' to avoid AttributeError and method binding issues
            if attr in ('id', 'type'):
                continue

            value = getattr(element, attr)
            if value is not None:
                element_data[attr] = value

        # Additional properties from IsDefinedBy relationships
        for definition in element.IsDefinedBy:
            if definition.is_a('IfcRelDefinesByProperties'):
                property_set = definition.RelatingPropertyDefinition
                if property_set.is_a('IfcPropertySet'):
                    for property in property_set.HasProperties:
                        if property.is_a('IfcPropertySingleValue'):
                            element_data[
                                property.Name] = property.NominalValue.wrappedValue if property.NominalValue else None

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

    if not os.path.exists(ifc_path):
        print(f"Error: IFC file not found at {ifc_path}")
    else:
        # Extract data and create the Excel file
        print("Starting extraction...")
        data = extract_ifc_data(ifc_path)
        print(f"Extracted {len(data)} elements.")
        create_excel(data, output_excel_path)
        print(f"Excel file created at {output_excel_path}")
