### If Dexcom has changed the form on their website (they seem to do that every once in a while)...
- go to https://dexcom.custhelp.com/app/webform
- right-click > Save Page As... > webforms/blank_form.html

### To set your personal autofill values
- on https://dexcom.custhelp.com/app/webform, fill out relevant fields with autocompletion values
  - fill out `Date Issue Occurred`, `Insertion Date`, and `Serial Number` with anything (**don't leave them blank**, we'll overwrite the dates and SN each time we run the shortcut)
- right-click > Save Page As... > **webforms/completed_webform.html**

### Generating default values and .js script
- run `python main.py`
  - this should generate `ios_script.js` and `user_values.json`
- ios shortcut will point to these when run


### Notes about iOS shortcut
- Open https://dexcom.custhelp.com/app/webform in Safari and run the shortcut from the share sheet. After it has run **Click the Address Line, add a space to get the search menu to pop up, then choose the correct address from the search menu to properly fill out the field** (failure to complete this step will result in an error when submitting the form)
- the shortcut inserts the JSON file into the variable `user_values` of the .js file - the placeholder it looks for is `***`
- it will look back in the chosen calendar for sensor info. It will match a line starting with `(21)` in the notes section to find the serial number
- it will prompt the user for `Date Issue Occurred`
- it will use the start date of the calendar event as the `Insertion Date`
