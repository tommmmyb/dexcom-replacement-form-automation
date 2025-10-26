from src.scrape_inputs import Form
import json
import argparse

def main(form, json_output):
    # get form information from html files
    user = Form(form)
    default = Form('webforms/blank_form.html')

    # save default form to json for reference
    default.dump('default/form_details.json')

    placeholders = {
        "event_date": "EVENT",
        "insertion_date": "INSERT",
        "transmitterid": "SERIAL"
    }

    # go through each form, picking out any value that has been modified,
    # and generate a line of javascript code to parse the new value and write it to the webform
    variables = {}
    variable_lines = []
    execution_lines = []
    for input_id, user_values in user.inputs.items():
        if input_id is not None and user_values['value'] != default.inputs[input_id]['value']:
            varname = input_id.split('.')[-1].lower()
            # insert placeholders for those variables which will be updated by the IOS shortcut prior to javascript execution
            for key, value in placeholders.items():
                if key in varname:
                    variables[varname] = value
                    break
                else:
                    variables[varname] = None
            if variables[varname] is None:
                variables[varname] = user_values['value']
            variable_lines.append(f'var {varname} = document.getElementById("{input_id}");\n')
            execution_lines.append(f'{varname}.value = json.{varname};\n')
            if user_values['type'] == 'select':
                execution_lines.append(f'{varname}.dispatchEvent(change);\n')    

    IOS_SCRIPT_COMMENT = \
"""// The IOS shortcut uses text replacement modify this script before executing it on the webpage.
// It looks for the `***` and inserts values as a json object that can then be parsed into `json`
// (it has to be done this way because some of the values come from `auto_gen_values.json`, and others from the IOS device.
// Text replacement is the only mechanism to pass variables from the IOS shortcut into a json/javascript file)
"""

    IOS_SCRIPT_HEADER = [
        "var user_values = '[***]'\n",
        IOS_SCRIPT_COMMENT,
        'var json = JSON.parse(user_values)[0];\n',
        'var change = new CustomEvent("change");\n'
    ]

    JS_SCRIPT_HEADER = [
        "import * as json from './user_values.json';\n",
        'var change = new CustomEvent("change");\n'
    ]

    # write the user's choices to a json file
    with open(json_output, 'w') as values:
        json.dump(variables, values, indent=4)

    # create a .js script compatible with the ios shortcut
    with open('js/ios_script.js', 'w') as js:
        js.writelines(IOS_SCRIPT_HEADER)
        js.writelines(variable_lines)
        js.writelines(execution_lines)
        js.writelines(['completion(1);\n'])

    # create a .js script compatible with desktop browsers
    with open('js/desktop_script.js', 'w') as js:
        js.writelines(JS_SCRIPT_HEADER)
        js.writelines(variable_lines)
        js.writelines(execution_lines)
                
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-d', '--demo', action='store_true')
    parser.add_argument('--html', type=str, default='webforms/completed_webform.html', help='path to html file with default values filled')
    args = parser.parse_args()
    file = args.html
    json_out = 'default/user_values.json'
    if args.demo:
        file = 'webforms/example_webform.html'
        json_out = 'default/example_values.json'
    main(file, json_out)