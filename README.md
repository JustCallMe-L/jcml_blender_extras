# Just Call Me 'L' - Blender Extras
The GitHub repository for any extra Blender stuff I find cool/interesting.





This is just a personal note, but these are the commands to run each time I want to update something:

Delete the stuff in the extensions folder
Click on the root folder name, type "cmd" and paste the following:


__Package SRC contents into a ZIP file, save it to extensions folder__
"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --command extension build --source-dir src --output-dir extensions

__Scan all the ZIP files, create an index.json.__
"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --command extension server-generate --repo-dir extensions

__Does the same as the previous, but with an added HTML... includes a drag-and-drop link for adding the repository to Blender__
"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --command extension server-generate --repo-dir extensions --html




FOR THE FUTURE, USE THESE FOR COMPILING REFERENCE
[BLENDER_EXE - CYCLES FOLDER] --command extension build --source-dir src\cycles_optimize --output-dir extensions 
[BLENDER_EXE - TOON SHADER FOLDER] --command extension build --source-dir src\toon_shaders --output-dir extensions
[BLENDER_EXE - EXTENSION GENERATE] --command extension server-generate --repo-dir extensions