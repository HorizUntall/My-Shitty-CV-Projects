import json

# Creating / Updating JSON Data File
def createData(data):

    with open('data.json', 'w') as file:
        json.dump(data, file, indent=4)

    return data

# Reading Data from JSON
def getData():
    try:
        with open('data.json', 'r') as file:
            data = json.load(file)
            return data
    except FileNotFoundError:
        return createData()