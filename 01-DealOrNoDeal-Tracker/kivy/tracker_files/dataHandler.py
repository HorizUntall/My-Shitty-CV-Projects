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
        data = {
            "widthRatio": 0.66875,
            "heightRatio": 0.7638888888888888,
            "gapXRatio": 0.2757009345794392,
            "gapYRatio": 0.1,
            "rows": 4,
            "cols": 4
        }
        return createData(data)